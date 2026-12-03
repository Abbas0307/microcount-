import os
import re
import urllib.request
import json
import pytest

BACKEND_HEALTH_URL = "http://127.0.0.1:8000/api/health"
FRONTEND_URL = "http://127.0.0.1:5173/"

def test_01_backend_health():
    req = urllib.request.urlopen(BACKEND_HEALTH_URL, timeout=5)
    assert req.status == 200
    data = json.loads(req.read().decode())
    assert data["status"] == "healthy"
    assert "onnx_runtime_active" in data
    assert len(data["models_available"]) >= 3

def test_02_frontend_dev_server_status():
    req = urllib.request.urlopen(FRONTEND_URL, timeout=5)
    assert req.status == 200
    html = req.read().decode()
    assert '<div id="root"></div>' in html
    assert 'MicroCount AI' in html

def test_03_error_boundary_implementation():
    eb_path = os.path.join("src", "components", "ErrorBoundary.jsx")
    assert os.path.exists(eb_path)
    content = open(eb_path, encoding="utf-8").read()
    assert "componentDidCatch" in content
    assert "getDerivedStateFromError" in content
    assert "Reload Workstation" in content

def test_04_main_jsx_error_boundary_wrap():
    main_path = os.path.join("src", "main.jsx")
    content = open(main_path, encoding="utf-8").read()
    assert "<ErrorBoundary>" in content
    assert "</ErrorBoundary>" in content

def test_05_app_jsx_hash_navigation():
    app_path = os.path.join("src", "App.jsx")
    content = open(app_path, encoding="utf-8").read()
    assert "handleHashSync" in content
    assert "hashchange" in content
    assert "ai-lab-section" in content
    assert "workflow" in content
    assert "science" in content
    assert "analytics" in content

def test_06_workflow_section_anchors():
    wf_path = os.path.join("src", "components", "SectionWorkflow.jsx")
    content = open(wf_path, encoding="utf-8").read()
    assert 'id="how-it-works"' in content
    assert 'id="workflow"' in content

def test_07_hero_scene_webgl_fallback():
    hero_path = os.path.join("src", "components", "HeroScene.jsx")
    content = open(hero_path, encoding="utf-8").read()
    assert "hasFallback" in content
    assert "try {" in content
    assert "catch (err)" in content
    assert "scientific-grid" in content

def test_08_verified_screenshots_exist():
    required_shots = [
        "PHASE30_HOME_VERIFIED.png",
        "PHASE30_SCIENCE_VERIFIED.png",
        "PHASE30_AI_LAB_VERIFIED.png",
        "PHASE30_ANALYTICS_VERIFIED.png",
        "PHASE30_MOBILE_VERIFIED.png"
    ]
    for s in required_shots:
        local_path = os.path.join("screenshots", s)
        assert os.path.exists(local_path), f"Missing screenshot {local_path}"
        assert os.path.getsize(local_path) > 10000, f"Screenshot {local_path} is too small"
