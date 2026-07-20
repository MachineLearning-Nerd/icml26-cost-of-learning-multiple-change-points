# Negative controls


---
<!-- trackio-cell
{"type": "markdown", "id": "cell_0de7ddaa8a9a", "created_at": "2026-07-20T10:01:00+00:00", "title": "Required failures"}
-->
The theory audit rejects a wrong effective-prechange mixture. A future empirical verifier must reject altered change points, altered source CSV bytes, and a baseline parameter mutation.


---
<!-- trackio-cell
{"type": "code", "id": "cell_0fe30934a706", "created_at": "2026-07-20T10:16:36+00:00", "title": "Run: python (exit 0)", "command": ["python", "-m", "pytest", "-q", "repro/tests"], "exit_code": 0, "duration_s": 9.321}
-->
````bash
$ python -m pytest -q repro/tests
````

exit 0 · 9.3s


````output
.......                                                                  [100%]
7 passed in 9.12s

````


---
<!-- trackio-cell
{"type": "code", "id": "cell_44bd136946e8", "created_at": "2026-07-20T10:25:13+00:00", "title": "Run: python (exit 0)", "command": ["python", "-m", "pytest", "-q", "repro/tests"], "exit_code": 0, "duration_s": 15.629}
-->
````bash
$ python -m pytest -q repro/tests
````

exit 0 · 15.6s


````output
.........                                                                [100%]
9 passed in 15.23s

````


---
<!-- trackio-cell
{"type": "code", "id": "cell_d72d0c4d0d5f", "created_at": "2026-07-20T10:31:06+00:00", "title": "Run: python (exit 0)", "command": ["python", "-m", "pytest", "-q", "repro/tests"], "exit_code": 0, "duration_s": 16.421}
-->
````bash
$ python -m pytest -q repro/tests
````

exit 0 · 16.4s


````output
..........                                                               [100%]
10 passed in 15.99s

````
