import json
import os
import tempfile
from threading import RLock
from typing import Dict, Optional, Any, Tuple
from fastapi import HTTPException, status

STUDENTS_FILE = "students.json"
_lock = RLock()
_cache: Optional[Dict[str, Dict[str, Any]]] = None

def _ensure_cache_loaded() -> Dict[str, Dict[str, Any]]:
    global _cache
    if _cache is not None:
        return _cache
    try:
        if not os.path.exists(STUDENTS_FILE):
            _cache = {}
            return _cache
        with open(STUDENTS_FILE, "r", encoding="utf-8") as f:
            _cache = json.load(f)
            if not isinstance(_cache, dict):
                _cache = {}
    except FileNotFoundError:
        _cache = {}
    except json.JSONDecodeError:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Storage file is corrupted.")
    except PermissionError:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Insufficient permissions to read students file.")
    return _cache

def _atomic_write(data: Dict[str, Dict[str, Any]]) -> None:
    tmp_dir = os.path.dirname(os.path.abspath(STUDENTS_FILE)) or "."
    with tempfile.NamedTemporaryFile("w", delete=False, dir=tmp_dir, encoding="utf-8") as tmp:
        json.dump(data, tmp, ensure_ascii=False, indent=2)
        temp_name = tmp.name
    os.replace(temp_name, STUDENTS_FILE)

def _save() -> None:
    global _cache
    if _cache is None:
        _cache = {}
    _atomic_write(_cache)

def get_student(username: str) -> Optional[Dict[str, Any]]:
    data = _ensure_cache_loaded()
    return data.get(username)

def create_student(username: str, hashed_password: str, grades: Optional[list] = None) -> Dict[str, Any]:
    if grades is None:
        grades = []
    with _lock:
        data = _ensure_cache_loaded()
        if username in data:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
        data[username] = {"hashed_password": hashed_password, "grades": grades}
        _save()
        return data[username]

def verify_credentials(username: str, password: str, verifier) -> Tuple[bool, Optional[Dict[str, Any]]]:
    student = get_student(username)
    if student is None:
        return False, None
    hashed = student.get("hashed_password", "")
    try:
        ok = verifier(password, hashed)
    except Exception:
        return False, None
    return ok, student

def get_grades(username: str) -> list:
    student = get_student(username)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return [str(g) for g in student.get("grades", [])]    