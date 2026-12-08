#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
promptlib Web 版界面（Flask）

提供网页形式的提示词库浏览、搜索、复制功能。
启动：python promptlib.py web  或  python webapp.py
访问：http://127.0.0.1:5000
"""

import json
import os

try:
    from flask import Flask, render_template, request, jsonify
except ImportError:
    Flask = None

from promptlib import load_data, pinyin_initial, normalize, DATA_FILE, USER_FILE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")


def create_app():
    app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
    return app


if Flask is not None:
    app = create_app()


def _search(keyword):
    """搜索逻辑，供 API 复用。"""
    data = load_data()
    kw = normalize(keyword)
    results = []
    for category, prompts in data.items():
        for p in prompts:
            title = p["title"]
            desc = p.get("description", "")
            prompt = p["prompt"]
            haystack = normalize(category + " " + title + " " + desc + " " + prompt)
            py = normalize(pinyin_initial(category + title + desc))
            if kw in haystack or kw in py:
                results.append({
                    "category": category,
                    "title": title,
                    "description": desc,
                    "prompt": prompt,
                })
    return results


if Flask is not None:
    @app.route("/")
    def index():
        return render_template("index.html")


    @app.route("/api/prompts")
    def api_prompts():
        """返回全部提示词数据。"""
        return jsonify(load_data())


    @app.route("/api/search")
    def api_search():
        """搜索提示词。"""
        keyword = request.args.get("q", "")
        if not keyword:
            return jsonify([])
        return jsonify(_search(keyword))
