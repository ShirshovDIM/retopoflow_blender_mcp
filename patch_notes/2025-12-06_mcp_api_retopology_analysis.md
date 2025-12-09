# Анализ API Blender MCP для ретопологии

**Дата:** 2025-12-06
**Версия:** 1.3.1 (обновлено с рекомендациями пользователя)
**Автор:** Claude Code Analysis

---

## Резюме

Проведён анализ текущего состава инструментов MCP API для Blender в контексте задач ретопологии. Выявлено, что при наличии базовых инструментов для работы с мешами, **критически не хватает семантических инструментов высокого уровня**, которые позволили бы ИИ-агенту выполнять качественную ретопологию вместо "умного децимирования".

---

## 1. ТЕКУЩЕЕ СОСТОЯНИЕ ИНСТРУМЕНТОВ

### 1.1 Базовые инструменты сцены ✅

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `get_scene_info` | ✅ Готов | Информация о сцене |
| `get_object_info` | ✅ Готов | Информация об объекте |
| `get_viewport_screenshot` | ✅ Готов | Скриншот вьюпорта |
| `execute_blender_code` | ✅ Готов | Выполнение Python кода |

**Оценка:** Достаточно для базовых операций.

---

### 1.2 Анализ меша ⚠️

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `mesh_stats` | ⚠️ Базовый | Счётчики вершин/рёбер/граней, tri/quad/ngon, non-manifold, sharp edges |
| `detect_topology_issues` | ⚠️ Базовый | Non-manifold, loose geometry, duplicates, inverted normals |

**Что есть:**
- Подсчёт вершин, рёбер, граней
- Разбивка по tri/quad/ngon (абсолютные числа)
- Подсчёт non-manifold рёбер
- Подсчёт sharp edges (>30°)
- Площадь поверхности, объём

**Чего критически не хватает:**
- ❌ **Процентное соотношение** quad/tri/ngon вместо абсолютных чисел
- ❌ **Распределение валентности вершин** (3, 4, 5+)
- ❌ **Подсчёт полюсов** (вершины с валентностью ≠ 4)
- ❌ **Aspect ratio полигонов** (вытянутость)
- ❌ **Анализ кривизны** поверхности
- ❌ **Региональный анализ** (где именно проблемы)

---

### 1.3 Ремешинг ✅

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `remesh_voxel` | ✅ Готов | Воксельный ремеш |
| `quadriflow_remesh` | ✅ Готов | QuadriFlow с target_faces |
| `decimate` | ✅ Готов | COLLAPSE/DISSOLVE/UNSUBDIVIDE |
| `shrinkwrap_reproject` | ✅ Готов | Проекция на highpoly |

**Оценка:** Хороший набор авто-ремеш инструментов. Не хватает `tris_to_quads`.

---

### 1.4 Модификаторы ✅

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `add_mirror_modifier` | ✅ Готов | Mirror с clip/bisect |
| `add_shrinkwrap_modifier` | ✅ Готов | Shrinkwrap для retopo |
| `add_weighted_normal_modifier` | ✅ Готов | Улучшение шейдинга |
| `add_data_transfer_modifier` | ✅ Готов | Перенос данных high→low |
| `add_decimate_modifier` | ✅ Готов | Decimate как модификатор |
| `add_laplacian_smooth_modifier` | ✅ Готов | Сглаживание |

**Оценка:** Полный набор модификаторов для retopo workflow.

---

### 1.5 Меш-операции ⚠️

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `symmetrize_mesh` | ✅ Готов | Симметризация |
| `smooth_vertices` | ✅ Готов | Сглаживание вершин |
| `recalculate_normals` | ✅ Готов | Пересчёт нормалей |
| `merge_by_distance` | ✅ Готов | Merge doubles |
| `delete_loose` | ✅ Готов | Удаление loose geometry |
| `dissolve_edge_loops` | ⚠️ Примитив | Dissolve выделенных рёбер |
| `knife_project` | ✅ Готов | Knife projection |

**Чего критически не хватает:**
- ❌ `select_edge_loop` — выделение петли рёбер
- ❌ `select_edge_ring` — выделение кольца рёбер
- ❌ `insert_edge_loop` — вставка петли
- ❌ `bridge_edge_loops` — соединение петель
- ❌ `grid_fill` — заполнение отверстий сеткой
- ❌ `relax_vertices` — релаксация (не то же что smooth) — **см. спецификацию ниже**
- ❌ `tris_to_quads` — конвертация треугольников в квады

#### Спецификация `relax_vertices`:

```python
def relax_vertices(
    object_name: str,
    region: dict | None = None,  # {"center": (x,y,z), "radius": float} или {"vertex_indices": [...]}
    iterations: int = 5,
    preserve_boundaries: bool = True,
    factor: float = 0.5  # степень релаксации 0.0-1.0
) -> dict:
    """
    Релаксация вершин — выравнивание распределения без изменения формы.
    В отличие от smooth, сохраняет общий объём и форму, только улучшает
    распределение вершин для более равномерной сетки.

    Возвращает:
    - success: bool
    - affected_vertices: int
    - avg_displacement: float
    """
```

**Модуль:** `src/tools/mesh_operations.py`

---

### 1.6 Выделение ⚠️

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `select_non_manifold` | ✅ Готов | Выделение non-manifold |

**Чего критически не хватает:**
- ❌ `select_by_trait` — выделение по критериям (ngons, tris, loose, poles)
- ❌ `select_similar` — выделение похожих элементов
- ❌ `select_region_by_curvature` — выделение по кривизне
- ❌ `grow_selection` / `shrink_selection` — расширение/сужение выделения

---

### 1.7 Вьюпорт ⚠️

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `set_view_projection` | ✅ Готов | ORTHO/PERSP |
| `align_view_to_axis` | ✅ Готов | FRONT/BACK/LEFT/RIGHT/TOP/BOTTOM |
| `frame_selected` | ✅ Готов | Фокус на выделении |

**Чего критически не хватает:**
- ❌ `set_shading_mode` — WIREFRAME/SOLID/MATERIAL/RENDERED
- ❌ `set_overlay_options` — show_wire, face_orientation, normals
- ❌ `get_topology_screenshot` — скриншот с видимой топологией

---

### 1.8 Шейдинг/UV ✅

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `mark_seams_by_angle` | ✅ Готов | Автоматические швы |
| `mark_sharp_by_angle` | ✅ Готов | Автоматические sharp edges |

**Оценка:** Базовый набор достаточен.

---

### 1.9 Запекание ✅

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `bake_normals` | ✅ Готов | Запекание normal map |
| `bake_ambient_occlusion` | ✅ Готов | Запекание AO |

**Оценка:** Достаточно для финализации.

---

### 1.10 Импорт/Экспорт ✅

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `import_reference` | ✅ Готов | OBJ/FBX/STL/PLY/DAE |
| `export_asset` | ✅ Готов | GLTF/FBX/OBJ/STL |

**Оценка:** Полный набор.

---

### 1.11 Вспомогательные ✅

| Инструмент | Статус | Описание |
|------------|--------|----------|
| `set_snapping` | ✅ Готов | Настройка snapping для retopo |
| `draw_xray_enable` | ✅ Готов | X-Ray overlay |
| Камера | ✅ Готов | align_to_view, set_projection, set_active |

---

## 2. КРИТИЧЕСКИЕ ПРОБЕЛЫ

### 2.1 Семантические метрики качества топологии 🔴

**Проблема:** Агент видит только "было 61k → стало 5k", но не понимает, что сетка стала мусорной.

**Требуется новый инструмент: `get_topology_quality`**

```python
def get_topology_quality(object_name: str) -> dict:
    """
    Возвращает:
    - quad_percentage: float  # % квадов
    - tri_percentage: float   # % треугольников
    - ngon_percentage: float  # % n-gons
    - valence_distribution: dict  # {3: count, 4: count, 5: count, 6+: count}
    - pole_count: int         # вершины с валентностью ≠ 4
    - pole_locations: list    # координаты полюсов
    - avg_aspect_ratio: float # средняя вытянутость полигонов
    - bad_aspect_count: int   # полигонов с aspect ratio > 4
    - quality_score: float    # общий балл 0-100
    """
```

---

### 2.2 Региональный анализ 🔴

**Проблема:** Агент не видит, ГДЕ именно проблемы в сетке.

**Требуется новый инструмент: `analyze_mesh_regions`**

```python
def analyze_mesh_regions(object_name: str) -> dict:
    """
    Возвращает:
    - regions: list of {
        center: (x, y, z),
        face_indices: list,
        dominant_type: "quad"|"tri"|"ngon",
        curvature: "flat"|"convex"|"concave",
        quality_score: float,
        issues: list of str
      }
    - problem_zones: list of region_ids with low quality
    """
```

---

### 2.3 Работа с Edge Loops 🔴

**Проблема:** Агент не может структурно работать с топологией — только глобальные операции.

**Требуются новые инструменты:**

| Инструмент | Описание |
|------------|----------|
| `select_edge_loop` | Выделить петлю по одному ребру |
| `select_edge_ring` | Выделить кольцо по одному ребру |
| `insert_edge_loop` | Вставить петлю с заданным числом разрезов |
| `bridge_edge_loops` | Соединить две петли поверхностью |
| `grid_fill` | Заполнить отверстие квадратной сеткой |

---

### 2.4 Создание Retopo-объекта 🔴

**Проблема:** Агент калечит исходный highpoly вместо создания нового lowpoly.

**Требуется новый инструмент: `create_retopo_setup`**

```python
def create_retopo_setup(
    source_object: str,
    retopo_name: str,
    initial_mesh: str = "PLANE"  # "PLANE"|"CUBE"|"SPHERE"|"EMPTY"
) -> dict:
    """
    Создаёт:
    1. Новый объект для ретопологии
    2. Shrinkwrap модификатор на source
    3. Включает face snapping
    4. Настраивает X-Ray overlay

    Возвращает имя созданного объекта.
    """
```

---

### 2.5 Визуализация топологии 🔴

**Проблема:** Агент видит только форму, но не структуру сетки.

**Требуются инструменты:**

| Инструмент | Описание |
|------------|----------|
| `set_shading_mode` | WIREFRAME/SOLID/MATERIAL |
| `set_overlay_options` | wireframe, face_orientation, normals, statistics |
| `get_topology_screenshot` | Скриншот с видимыми рёбрами и face orientation |

---

### 2.6 Оценка результата ретопологии 🔴

**Проблема:** Нет инструмента для сравнения high/low и оценки успеха.

**Требуется новый инструмент: `evaluate_retopology`**

```python
def evaluate_retopology(
    high_poly: str,
    low_poly: str,
    # Threshold параметры с дефолтами:
    quad_threshold: float = 0.85,        # passed если quad_ratio >= 0.85
    distance_threshold: float = 0.01,    # passed если distance_max <= 0.01 (в единицах сцены)
    coverage_threshold: float = 0.95,    # passed если distance_coverage >= 0.95
    valence_threshold: float = 0.80      # passed если >= 80% вершин имеют валентность 4
) -> dict:
    """
    Возвращает:
    - distance_max: float      # максимальное отклонение
    - distance_avg: float      # среднее отклонение
    - distance_coverage: float # % поверхности в пределах threshold
    - quad_ratio: float        # % квадов в low_poly
    - valence_ratio: float     # NEW: % вершин с валентностью 4
    - polycount_ratio: float   # low/high
    - quality_grade: str       # "A"|"B"|"C"|"D"|"F"
    - issues: list of str      # список проблем
    - passed: bool             # True если все thresholds соблюдены
    - passed_criteria: dict    # детализация по каждому критерию
    """
```

**Критерии `passed` (все должны выполняться):**
| Критерий | Default | Описание |
|----------|---------|----------|
| `quad_ratio >= quad_threshold` | 85% | Процент квадов |
| `distance_max <= distance_threshold` | 0.01 units | Максимальное отклонение |
| `distance_coverage >= coverage_threshold` | 95% | Покрытие поверхности |
| `valence_ratio >= valence_threshold` | 80% | Вершины с валентностью 4 |

**Модуль:** `src/tools/topology_evaluation.py`

---

### 2.7 Управление камерой вьюпорта 🔴

**Проблема:** Агент не может позиционировать камеру для детального осмотра проблемных регионов.

**Текущие инструменты:**
- `align_view_to_axis` — только фиксированные виды (FRONT, TOP, etc.)
- `frame_selected` — только на выделенных объектах

**Требуются новые инструменты:**

#### `orbit_view` — орбитальное вращение

```python
def orbit_view(
    target: str,                    # имя объекта ИЛИ "POINT"
    point: tuple | None = None,     # (x, y, z) если target="POINT"
    yaw_delta: float = 0.0,         # горизонтальный поворот в градусах
    pitch_delta: float = 0.0,       # вертикальный поворот в градусах
    distance_delta: float = 0.0     # изменение расстояния (+ = отдаление)
) -> dict:
    """
    Орбитальное вращение камеры вокруг точки/объекта.

    Возвращает:
    - success: bool
    - new_rotation: (yaw, pitch)
    - new_distance: float
    """
```

#### `focus_view_on_point` — фокус на точке

```python
def focus_view_on_point(
    point: tuple,           # (x, y, z) координаты точки фокуса
    distance: float = 5.0,  # расстояние камеры от точки
    view_angle: tuple | None = None  # (yaw, pitch) или None для сохранения текущего
) -> dict:
    """
    Позиционирует камеру вьюпорта на указанной точке в 3D пространстве.

    Возвращает:
    - success: bool
    - view_matrix: list  # 4x4 матрица вида
    """
```

#### `save_view_preset` / `load_view_preset` — пресеты камеры

```python
def save_view_preset(name: str) -> dict:
    """Сохраняет текущую позицию/ориентацию камеры вьюпорта."""

def load_view_preset(name: str) -> dict:
    """Восстанавливает ранее сохранённую позицию камеры."""
```

**Модуль:** `src/tools/viewport_camera.py`

---

### 2.8 Макро-инструменты для инспекции 🔴

**Проблема:** Для осмотра региона агенту нужно выполнить 3-4 отдельных действия.

**Требуется новый инструмент: `inspect_region`**

```python
def inspect_region(
    object_name: str,
    region_id: int | None = None,           # ID региона из analyze_mesh_regions
    region_center: tuple | None = None,     # альтернатива: (x, y, z)
    view_mode: str = "WIREFRAME",           # "WIREFRAME"|"SOLID"|"XRAY"
    overlays: list | None = None,           # ["face_orientation", "normals", "statistics"]
    capture_screenshot: bool = True
) -> dict:
    """
    Комбинированный инструмент для детального осмотра региона меша.

    Выполняет:
    1. Позиционирует камеру на регион (focus_view_on_point)
    2. Устанавливает режим отображения (set_shading_mode)
    3. Включает нужные overlays
    4. Делает скриншот если capture_screenshot=True

    Возвращает:
    - success: bool
    - region_stats: dict       # статистика региона (quad%, poles, issues)
    - screenshot_path: str     # путь к скриншоту если requested
    - view_state: dict         # текущее состояние вьюпорта
    """
```

**Модуль:** `src/tools/inspection_macros.py`

---

## 3. ИНСТРУМЕНТЫ, КОТОРЫЕ НЕ НУЖНО ТРОГАТЬ

Следующие инструменты полностью функциональны и не требуют изменений:

- ✅ Все модификаторы (mirror, shrinkwrap, weighted_normal, data_transfer, decimate, laplacian_smooth)
- ✅ Базовые меш-операции (symmetrize, smooth, normals, merge, delete_loose)
- ✅ Ремеш-операторы (voxel, quadriflow, decimate, shrinkwrap_reproject)
- ✅ Baking (normals, AO)
- ✅ Import/Export
- ✅ Snapping settings
- ✅ Camera operations
- ✅ Seam/Sharp marking
- ✅ Scene info, object info
- ✅ Execute code (как fallback)

---

## 4. ИНСТРУМЕНТЫ, ТРЕБУЮЩИЕ ДОРАБОТКИ

### 4.1 `mesh_stats` — добавить процентные метрики

**Текущее:** Только абсолютные числа tri/quad/ngon.

**Требуется добавить:**
```python
{
    "quad_percentage": 85.2,
    "tri_percentage": 10.5,
    "ngon_percentage": 4.3,
    "quality_score": 78  # на основе процента квадов
}
```

### 4.2 `detect_topology_issues` — добавить валентность и полюса

**Текущее:** Non-manifold, loose, duplicates, inverted normals.

**Требуется добавить:**
```python
{
    "high_valence_vertices": [{"index": 123, "valence": 6}, ...],
    "poles_count": 45,
    "elongated_faces": [{"index": 456, "aspect_ratio": 8.2}, ...]
}
```

### 4.3 `dissolve_edge_loops` — добавить выбор петель

**Текущее:** Работает только с текущим выделением.

**Требуется:** Параметр для указания критерия выбора петель.

---

## 5. ПРИОРИТЕТЫ РЕАЛИЗАЦИИ

### Приоритет 1 (Критично для ретопологии) 🔴

1. **`get_topology_quality`** — без этого агент слеп к качеству
2. **`evaluate_retopology`** — с threshold значениями для `passed`
3. **`create_retopo_setup`** — правильный workflow вместо калечения highpoly
4. **`set_shading_mode`** + **`get_topology_screenshot`** — визуальный контроль
5. **`focus_view_on_point`** — базовое позиционирование камеры на точку

### Приоритет 2 (Важно для качества) 🟡

6. **Edge loop операции** — select_edge_loop, insert_edge_loop, bridge_edge_loops
7. **`analyze_mesh_regions`** — понимание где проблемы
8. **`select_by_trait`** — выделение ngons, tris, poles
9. **`orbit_view`** — орбитальное управление камерой
10. **`inspect_region`** — макро для детального осмотра региона

### Приоритет 3 (Улучшения) 🟢

11. Улучшение `mesh_stats` — процентные метрики
12. Улучшение `detect_topology_issues` — валентность, полюса
13. **`grid_fill`** — заполнение отверстий
14. **`relax_vertices`** — релаксация с полной API
15. **`tris_to_quads`** — конвертация после авто-ремеш
16. **`save_view_preset`** / **`load_view_preset`** — пресеты камеры

---

## 6. РЕКОМЕНДУЕМАЯ АРХИТЕКТУРА НОВЫХ ИНСТРУМЕНТОВ

### Файловая структура:
```
src/tools/
├── topology_analysis.py      # NEW: get_topology_quality, analyze_mesh_regions
├── topology_evaluation.py    # NEW: evaluate_retopology (с threshold params)
├── edge_loops.py             # NEW: select_edge_loop, insert_edge_loop, bridge_edge_loops
├── retopo_workflow.py        # NEW: create_retopo_setup, project_vertices
├── viewport_advanced.py      # NEW: set_shading_mode, set_overlay_options, get_topology_screenshot
├── viewport_camera.py        # NEW: orbit_view, focus_view_on_point, save/load_view_preset
├── inspection_macros.py      # NEW: inspect_region
├── selection_advanced.py     # NEW: select_by_trait, select_similar
├── mesh_conversion.py        # NEW: tris_to_quads, grid_fill
└── mesh_operations.py        # EXTEND: add relax_vertices
```

### Соответствующие handlers в addon:
```
src/blender_handlers/
├── topology_analysis.py
├── topology_evaluation.py
├── edge_loops.py
├── retopo_workflow.py
├── viewport_advanced.py
├── viewport_camera.py        # NEW
├── inspection_macros.py      # NEW
├── selection_advanced.py
└── mesh_conversion.py
```

---

## 7. ЗАКЛЮЧЕНИЕ

**Текущее состояние:** ~63 инструмента, из которых большинство работает корректно для базовых операций.

**Проблема:** Инструменты оптимизированы для **выполнения операций**, но не для **понимания результата**. Агент может делать decimate, но не может понять, что результат плохой.

**Решение:** Добавить ~18-22 новых семантических инструментов, фокусированных на:
1. **Анализе качества** (не только счётчиках)
2. **Визуальном контроле** (видеть топологию)
3. **Структурных операциях** (edge loops, не глобальные)
4. **Оценке результата** (pass/fail критерии с настраиваемыми thresholds)
5. **Управлении камерой** (позиционирование для детального осмотра)
6. **Макро-инструментах** (комбинированные операции для эффективности)

Это превратит агента из "исполнителя команд" в "думающего ретополога".

---

*Отчёт подготовлен на основе анализа кодовой базы blender-mcp v1.3.0*
*Обновлено: 2025-12-06 — добавлены спецификации для relax_vertices, threshold критерии evaluate_retopology, инструменты управления камерой (orbit_view, focus_view_on_point, save/load_view_preset), макро-инструмент inspect_region*
