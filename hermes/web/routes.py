"""
Web 管理界面路由

提供 Hermes 网关的 Web 管理界面和 JSON API

⚠️ Jinja2 页面已迁移到 Vue SPA，这些路由改为 302 跳转
JSON API 仍然保留，供 Vue 前端使用
"""

import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel

from hermes.core.config import settings
from hermes.core.logging import get_logger

logger = get_logger("hermes.web.routes")

# 项目根目录
BASE_DIR = Path(__file__).parent.parent.parent

# Jinja2 页面路由器（302 跳转到 Vue）
router = APIRouter(tags=["Web 管理界面"])

# JSON API 路由器（供 Vue 前端使用）
api_router = APIRouter(prefix="/api", tags=["Web API"])

# 启动时间（用于计算运行时间）
START_TIME = time.time()


def get_uptime() -> str:
    """获取运行时间（格式化）"""
    seconds = int(time.time() - START_TIME)

    if seconds < 60:
        return f"{seconds} 秒"
    elif seconds < 3600:
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes} 分 {secs} 秒"
    elif seconds < 86400:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours} 小时 {minutes} 分"
    else:
        days = seconds // 86400
        hours = (seconds % 86400) // 3600
        return f"{days} 天 {hours} 小时"


# ============================================================
# Jinja2 页面路由 - 302 跳转到 Vue SPA
# ============================================================

@router.get("/dashboard", include_in_schema=False)
async def dashboard():
    """仪表盘页面 - 302 跳转到 Vue"""
    return RedirectResponse(url="/app/#/", status_code=302)


@router.get("/services", include_in_schema=False)
async def services_page():
    """服务目录页面 - 302 跳转到 Vue"""
    return RedirectResponse(url="/app/#/services", status_code=302)


@router.get("/routes", include_in_schema=False)
async def routes_page():
    """路由规则页面 - 302 跳转到 Vue"""
    return RedirectResponse(url="/app/#/routes", status_code=302)


@router.get("/metrics-view", include_in_schema=False)
async def metrics_page():
    """指标监控页面 - 302 跳转到 Vue"""
    return RedirectResponse(url="/app/#/metrics", status_code=302)


@router.get("/routes/edit", include_in_schema=False)
async def routes_edit_page():
    """本地路由配置编辑页面 - 302 跳转到 Vue"""
    return RedirectResponse(url="/app/#/routes/edit", status_code=302)


# ============================================================
# JSON API - 供 Vue 前端使用
# ============================================================

@api_router.get("/stats")
async def api_stats(request: Request):
    """
    获取实时统计数据

    返回网关运行状态、路由数量、请求指标等
    """
    from hermes.observability.metrics import metrics_collector

    route_cache = request.app.state.route_cache
    plugin_chain = request.app.state.plugin_chain

    stats = metrics_collector.get_stats()
    stats["uptime"] = get_uptime()
    stats["route_count"] = route_cache.route_count
    stats["local_route_count"] = route_cache.local_route_count
    stats["remote_route_count"] = route_cache.remote_route_count
    stats["plugin_count"] = len(plugin_chain.plugins)
    stats["registry_enabled"] = settings.registry_enabled
    stats["registry_available"] = route_cache.registry_available
    stats["last_update"] = (
        datetime.fromtimestamp(route_cache.last_update).isoformat()
        if route_cache.last_update > 0 else None
    )

    return stats


@api_router.get("/services")
async def api_services(request: Request):
    """
    获取已注册的服务列表

    返回从 ServiceAtlas 获取的所有服务信息
    """
    route_cache = request.app.state.route_cache
    services = route_cache.get_services()

    services_data = []
    for s in services:
        # 从 base_url 解析 host 和 port
        from urllib.parse import urlparse
        parsed = urlparse(s.base_url)
        host = parsed.hostname or ""
        port = parsed.port or (443 if parsed.scheme == "https" else 80)

        services_data.append({
            "id": s.id,
            "name": s.name,
            "status": s.status,
            "description": s.description,
            "icon": s.icon,
            "base_url": s.base_url,
            "gateway_path": f"/{s.id}/",  # Hermes 代理路径
            "service_type": s.service_type,
            "host": host,
            "port": port,
            "is_gateway": False,  # 从 ServiceAtlas 获取的服务信息中没有这个字段
        })

    return {
        "total": len(services_data),
        "services": services_data,
    }


@api_router.get("/routes")
async def api_routes(request: Request):
    """
    获取当前加载的所有路由规则

    包含从 ServiceAtlas 获取的远程路由和本地配置的路由
    """
    route_cache = request.app.state.route_cache
    routes = route_cache.get_routes()

    route_list = []
    for route in routes:
        route_list.append({
            "id": route.id,
            "path_pattern": route.path_pattern,
            "methods": getattr(route, "methods", "*"),
            "target_service_id": route.target_service_id,
            "target_service": {
                "name": route.target_service.name,
                "base_url": route.target_service.base_url,
                "status": route.target_service.status,
                "healthy": route.target_service.healthy,
            } if route.target_service else None,
            "strip_prefix": route.strip_prefix,
            "strip_path": route.strip_path,
            "priority": route.priority,
            "enabled": route.enabled,
            "is_local": getattr(route, "is_local", False),
            "auth_config": {
                "require_auth": route.auth_config.require_auth,
                "public_paths": route.auth_config.public_paths,
            } if route.auth_config else None,
        })

    return {
        "total": len(route_list),
        "routes": route_list,
        "local_count": route_cache.local_route_count,
        "remote_count": route_cache.remote_route_count,
        "last_update": (
            datetime.fromtimestamp(route_cache.last_update).isoformat()
            if route_cache.last_update > 0 else None
        ),
        "is_stale": route_cache.is_stale,
    }


@api_router.get("/metrics/summary")
async def api_metrics_summary(request: Request):
    """
    获取指标摘要

    返回请求统计、路由统计等性能指标
    """
    from hermes.observability.metrics import metrics_collector

    stats = metrics_collector.get_stats()
    route_stats = metrics_collector.get_route_stats()

    # 将 stats 字段展开到顶层，保持与前端期望的数据结构一致
    return {
        **stats,  # 展开 stats 字典到顶层
        "route_stats": route_stats,
    }


@api_router.get("/plugins")
async def api_plugins(request: Request):
    """
    获取插件列表

    返回已加载的插件信息
    """
    plugin_chain = request.app.state.plugin_chain

    plugins = []
    for p in plugin_chain.plugins:
        plugins.append({
            "name": p.name,
            "priority": p.priority,
            "enabled": p.enabled,
        })

    return {
        "total": len(plugins),
        "plugins": plugins,
    }


# ============================================================
# 本地路由配置 API
# ============================================================

class LocalRoutesContent(BaseModel):
    """本地路由配置内容"""
    content: str


def get_local_routes_file() -> Path:
    """获取本地路由配置文件路径"""
    local_routes_file = Path(settings.local_routes_file)
    if not local_routes_file.is_absolute():
        local_routes_file = BASE_DIR / settings.local_routes_file
    return local_routes_file


@api_router.get("/routes/local")
async def get_local_routes_content():
    """获取本地路由配置文件内容"""
    local_routes_file = get_local_routes_file()

    if not local_routes_file.exists():
        return {"content": "", "exists": False}

    try:
        content = local_routes_file.read_text(encoding="utf-8")
        return {"content": content, "exists": True}
    except Exception as e:
        logger.error(f"读取本地路由配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"读取配置失败: {e}")


@api_router.put("/routes/local")
async def save_local_routes_content(request: Request, data: LocalRoutesContent):
    """
    保存本地路由配置文件

    保存后自动重新加载路由规则
    """
    local_routes_file = get_local_routes_file()

    # 先验证 YAML 语法
    try:
        import yaml
        config = yaml.safe_load(data.content)
    except yaml.YAMLError as e:
        raise HTTPException(status_code=400, detail=f"YAML 语法错误: {e}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"解析失败: {e}")

    # 验证配置结构
    if config and not isinstance(config, dict):
        raise HTTPException(status_code=400, detail="配置必须是 YAML 字典格式")

    # 保存文件
    try:
        # 确保目录存在
        local_routes_file.parent.mkdir(parents=True, exist_ok=True)
        local_routes_file.write_text(data.content, encoding="utf-8")
        logger.info(f"本地路由配置已保存: {local_routes_file}")
    except Exception as e:
        logger.error(f"保存本地路由配置失败: {e}")
        raise HTTPException(status_code=500, detail=f"保存失败: {e}")

    # 重新加载路由
    route_cache = request.app.state.route_cache
    route_cache.reload_local_routes()

    return {
        "success": True,
        "message": "配置已保存并重新加载",
        "local_routes": route_cache.local_route_count,
        "total_routes": route_cache.route_count,
    }


@api_router.post("/routes/local/validate")
async def validate_local_routes_content(data: LocalRoutesContent):
    """验证本地路由配置语法"""
    try:
        import yaml
        config = yaml.safe_load(data.content)
    except yaml.YAMLError as e:
        return JSONResponse({
            "valid": False,
            "error": f"YAML 语法错误: {e}",
        }, status_code=400)
    except Exception as e:
        return JSONResponse({
            "valid": False,
            "error": f"解析失败: {e}",
        }, status_code=400)

    # 检查配置结构
    if config is None:
        return {
            "valid": True,
            "route_count": 0,
            "message": "配置为空",
        }

    if not isinstance(config, dict):
        return JSONResponse({
            "valid": False,
            "error": "配置必须是 YAML 字典格式",
        }, status_code=400)

    routes = config.get("routes", [])
    if not isinstance(routes, list):
        return JSONResponse({
            "valid": False,
            "error": "'routes' 必须是列表",
        }, status_code=400)

    # 验证每条路由
    errors = []
    for i, route in enumerate(routes):
        if not isinstance(route, dict):
            errors.append(f"路由 #{i+1}: 必须是字典格式")
            continue
        if not route.get("path_pattern"):
            errors.append(f"路由 #{i+1}: 缺少 path_pattern")
        if not route.get("target_url") and not route.get("target_service_id"):
            errors.append(f"路由 #{i+1}: 必须指定 target_url 或 target_service_id")

    if errors:
        return JSONResponse({
            "valid": False,
            "error": "; ".join(errors),
        }, status_code=400)

    return {
        "valid": True,
        "route_count": len(routes),
        "message": f"验证通过，共 {len(routes)} 条规则",
    }
