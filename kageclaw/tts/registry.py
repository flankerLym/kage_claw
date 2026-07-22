from importlib.metadata import entry_points
from loguru import logger
from kageclaw.tts.base import BaseTTS

def discover_local_tts_plugins() -> dict[str, type[BaseTTS]]:
    """Discover local TTS plugins stored in the user's plugins directory."""
    import sys
    import pkgutil
    import importlib
    from kageclaw.config.paths import get_plugins_dir

    plugins_dir = get_plugins_dir()
    if str(plugins_dir) not in sys.path:
        sys.path.append(str(plugins_dir))

    plugins: dict[str, type[BaseTTS]] = {}
    if not plugins_dir.exists():
        return plugins

    for _, name, ispkg in pkgutil.iter_modules([str(plugins_dir)]):
        if not ispkg:
            continue
        if name in sys.modules:
            del sys.modules[name]
        try:
            mod = importlib.import_module(name)
            for attr in dir(mod):
                obj = getattr(mod, attr)
                if isinstance(obj, type) and issubclass(obj, BaseTTS) and obj is not BaseTTS:
                    short_name = name.replace("kageclaw-tts-", "").replace("kageclaw_tts_", "").replace("kageclaw_", "")
                    plugins[short_name] = obj
                    break
        except Exception as e:
            logger.warning("Failed to load local TTS plugin {}: {}", name, e)

    return plugins


def discover_tts_plugins() -> dict[str, type[BaseTTS]]:
    plugins: dict[str, type[BaseTTS]] = {}
    for ep in entry_points(group="kageclaw.tts"):
        try:
            cls = ep.load()
            if isinstance(cls, type) and issubclass(cls, BaseTTS):
                plugins[ep.name] = cls
        except Exception as e:
            logger.debug("Failed to load TTS plugin {}: {}", ep.name, e)
            
    local_plugins = discover_local_tts_plugins()
    return {**plugins, **local_plugins}
