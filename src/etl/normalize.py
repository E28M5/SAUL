from __future__ import annotations
import re
from datetime import datetime
from typing import Optional, Tuple, Dict
import unidecode
import pycountry

def normalize_bank_name(name: str) -> str:
    if not name:
        return ''
    name = unidecode.unidecode(name)
    name = name.lower().strip()
    name = re.sub(r'[^a-z0-9 ]', '', name)
    name = re.sub(r'\b(branch|london|ho|plc|inc|corp|bank)\b', '', name)
    name = re.sub(r'\s+', ' ', name)
    return name.strip()

def normalize_country(iso: str, name: str) -> Optional[str]:
    if iso:
        try:
            return pycountry.countries.get(alpha_3=iso.upper()).alpha_3
        except:
            pass
    if name:
        try:
            return pycountry.countries.lookup(name).alpha_3
        except:
            pass
    return None

def parse_date(date_str: str) -> Optional[datetime]:
    try:
        return datetime.strptime(date_str, '%Y-%m-%d')
    except Exception:
        return None
