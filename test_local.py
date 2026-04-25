"""
Script test nhanh translation service khi chạy local.
Chạy: python test_local.py
"""
import sys
import requests
import json

# Fix Unicode output trên Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_URL = "http://localhost:8001"


def test_health():
    print("\n=== Health Check ===")
    r = requests.get(f"{BASE_URL}/health")
    print(json.dumps(r.json(), indent=2, ensure_ascii=False))


def test_batch():
    print("\n=== Batch Translation (vi -> ja) ===")
    payload = {
        "targetLang": "ja",
        "fields": {
            "name": "Bai bien My Khe",
            "shortDescription": "Bai bien dep noi tieng tai Da Nang",
            "locationName": "Da Nang, Viet Nam",
        }
    }
    r = requests.post(f"{BASE_URL}/translate/batch", json=payload)
    print(json.dumps(r.json(), indent=2, ensure_ascii=False))

    print("\n=== Batch Translation (vi -> ko) ===")
    payload["targetLang"] = "ko"
    r = requests.post(f"{BASE_URL}/translate/batch", json=payload)
    print(json.dumps(r.json(), indent=2, ensure_ascii=False))

    print("\n=== Batch Translation (vi -> en) ===")
    payload["targetLang"] = "en"
    r = requests.post(f"{BASE_URL}/translate/batch", json=payload)
    print(json.dumps(r.json(), indent=2, ensure_ascii=False))


def test_single():
    print("\n=== Single Translation (vi -> en) ===")
    payload = {
        "text": "Workshop lam gom thu cong truyen thong Viet Nam",
        "targetLang": "en"
    }
    r = requests.post(f"{BASE_URL}/translate/text", json=payload)
    print(json.dumps(r.json(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    test_health()
    test_batch()
    test_single()
