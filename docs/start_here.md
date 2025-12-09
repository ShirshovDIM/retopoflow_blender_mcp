# 🚀 Быстрый старт BlenderMCP

## ✅ Проверьте готовность системы

```bash
# 1. Проверьте Python
python --version
# Должно быть >= 3.10

# 2. Проверьте uv
uv --version
# Если не установлен:
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# 3. Проверьте импорты (опционально)
cd D:\repos\blender-mcp
python test_imports.py
# Должен показать: ✅ ALL TESTS PASSED
```

## 📋 3 Шага для запуска

### Шаг 1: Blender Addon (5 минут)

1. **Откройте Blender**
2. **Edit → Preferences → Add-ons**
3. **Install...** → выберите `D:\repos\blender-mcp\addon.py`
4. **Включите** addon галочкой
5. В **3D Viewport** нажмите **N** → вкладка **"BlenderMCP"**
6. **Нажмите "Connect to Claude"** ← ВАЖНО!

✅ Оставьте Blender открытым!

### Шаг 2: Claude Desktop Config (2 минуты)

1. Откройте **Claude Desktop**
2. **Settings (⚙️) → Developer → Edit Config**
3. Добавьте в JSON:

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["blender-mcp"]
    }
  }
}
```

4. **Сохраните** файл
5. **Полностью закройте** Claude Desktop
6. **Откройте** Claude Desktop снова

### Шаг 3: Тест подключения (1 минута)

Напишите в Claude:

```
List all available Blender MCP tools
```

**Ожидаете:** ~24 инструмента включая:
- get_scene_info
- mesh_stats
- voxel_remesh
- quadriflow_remesh
- и другие...

Увидите иконку 🔨 (молоток) → подключение работает!

## 🎯 Первые команды

### Простой тест

```
Get information about the current Blender scene
```

### Создать объект

```
Create a UV sphere and tell me its statistics
```

### Retopo тест

```
Apply voxel remesh to the sphere with voxel size 0.1
```

### Guided Workflow

```
Use the retopo_pipeline prompt to guide me through retopology
```

## 📚 Следующие шаги

После успешного запуска:

- 📖 Читайте [QUICKSTART.md](QUICKSTART.md) - полная инструкция
- 🎓 Изучайте [README.md](README.md#retopology-guide) - retopo workflows
- 🏗️ Для разработчиков: [ARCHITECTURE.md](ARCHITECTURE.md)

## ⚠️ Частые проблемы

### "Could not connect to Blender"

- ✅ Blender открыт?
- ✅ Addon включён?
- ✅ Нажали "Connect to Claude"?

### Hammer icon не видно

- ✅ Claude полностью перезапущен?
- ✅ JSON конфиг валидный?
- ✅ `uv` установлен?

### Первая команда не работает

- Это нормально! Попробуйте ещё раз

## 🎉 Готово!

Теперь вы можете управлять Blender через Claude!

**Полная документация:** [QUICKSTART.md](QUICKSTART.md)
