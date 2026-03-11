from __future__ import annotations

import functools
import json
import sqlite3

from typing import Union
from pathlib import Path



def sqlite_cache(*, cache_path: Union[str, Path]):
    db = sqlite3.connect(cache_path)
    cursor = db.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS cache (
            id INTEGER PRIMARY KEY,
            function TEXT,
            args BLOB,
            kwargs BLOB,
            result BLOB
        )
    """
    )
    db.commit()

    def decorator(fn):
        func_key = fn.__name__

        @functools.wraps(fn)
        def decorated(*args, **kw):
            args_key = json.dumps(args)
            kwargs_key = json.dumps(kw)
            cursor.execute(
                'SELECT result FROM cache WHERE function=? AND args=? AND kwargs=?',
                (func_key, args_key, kwargs_key)
            )
            cached_result = cursor.fetchone()
            if cached_result:
                (data, ) = cached_result
                return json.loads(data)
            
            result = fn(*args, **kw)

            cursor.execute(
                'INSERT INTO cache (function, args, kwargs, result) VALUES (?, ?, ?, ?)',
                (func_key, args_key, kwargs_key, json.dumps(result))
            )
            db.commit()

            return result

        return decorated
    return decorator