#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from fastapi import FastAPI
from starlette.staticfiles import StaticFiles
from core.conf import settings
from core.path_conf import STATIC_DIR, UPLOAD_DIR
from agents.tools import discover_agents
from utils.agent_manager import agent_manager
from app.router import router as api_router


def register_agents(app: FastAPI):
    """
    注册 agents
    """
    agents = discover_agents()
    agent_manager.register_agents(agents)
    app.state.agents = agent_manager.list_agents()  # for frontend display

def register_app() -> FastAPI:
    """注册 FastAPI 应用"""
    app = FastAPI(
        title=settings.FASTAPI_TITLE,
        version=settings.FASTAPI_VERSION,
        description=settings.FASTAPI_DESCRIPTION,
        docs_url=settings.FASTAPI_DOCS_URL,
        redoc_url=settings.FASTAPI_REDOC_URL,
        openapi_url=settings.FASTAPI_OPENAPI_URL,
    )

    # 注册组件
    register_static_file(app)
    register_router(app)
    register_agents(app)

    return app


def register_static_file(app: FastAPI) -> None:
    """
    注册静态资源服务

    :param app: FastAPI 应用实例
    :return:
    """
    # 上传静态资源
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
    app.mount('/static/upload', StaticFiles(directory=UPLOAD_DIR), name='upload')

    # 固有静态资源
    if settings.FASTAPI_STATIC_FILES:
        app.mount('/static', StaticFiles(directory=STATIC_DIR), name='static')


def register_router(app: FastAPI) -> None:
    """
    注册路由

    :param app: FastAPI 应用实例
    :return:
    """
    # API 路由
    app.include_router(api_router)


