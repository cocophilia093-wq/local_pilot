"""LocalPilot 插件入口。"""
from __future__ import annotations

from pathlib import Path

from src.app.plugin_system.base import BasePlugin, register_plugin
from src.kernel.logger import get_logger

from .agent import LocalPilotAgent
from .command import LocalPilotCommand
from .config import LocalPilotConfig

logger = get_logger("local_pilot_plugin")


@register_plugin
class LocalPilotPlugin(BasePlugin):
    """Neo-MoFox 本地计算机操控智能体。"""

    plugin_name: str = "local_pilot"
    plugin_description: str = "Neo-MoFox 本地计算机操控智能体"
    plugin_version: str = "0.8.0"

    configs: list[type] = [LocalPilotConfig]
    dependent_components: list[str] = []

    def get_components(self) -> list[type]:
        """返回插件组件。"""

        if not isinstance(self.config, LocalPilotConfig):
            logger.error("插件配置类型错误，无法加载 local_pilot 组件")
            return []
        if not self.config.plugin.enabled:
            return []
        return [LocalPilotCommand, LocalPilotAgent]

    async def on_plugin_loaded(self) -> None:
        """插件加载时初始化通用路径与工作区目录。"""

        if not isinstance(self.config, LocalPilotConfig):
            logger.error("插件配置类型错误，跳过加载日志")
            return

        project_root = self._resolve_project_root()
        desktop_dir = self._resolve_desktop_dir()
        workspace = self._resolve_workspace_dir(project_root)
        screenshots_dir = workspace / "screenshots"

        workspace.mkdir(parents=True, exist_ok=True)
        screenshots_dir.mkdir(parents=True, exist_ok=True)

        self.config.workspace.project_root = self._path_text(project_root)
        self.config.workspace.desktop_dir = self._path_text(desktop_dir)
        self.config.workspace.workspace_dir = self._path_text(workspace)

        default_roots = [project_root, desktop_dir, workspace]
        if not self.config.workspace.allowed_roots:
            self.config.workspace.allowed_roots = [self._path_text(root) for root in default_roots]
        else:
            for root in default_roots:
                root_str = self._path_text(root)
                if root_str not in self.config.workspace.allowed_roots:
                    self.config.workspace.allowed_roots.append(root_str)

        logger.info(
            f"LocalPilot 已加载，project_root={self.config.workspace.project_root}，"
            f"desktop_dir={self.config.workspace.desktop_dir}，"
            f"workspace={self.config.workspace.workspace_dir}，"
            f"allowed_roots={self.config.workspace.allowed_roots}"
        )

    def _resolve_project_root(self) -> Path:
        """解析 Neo-MoFox 项目根目录。"""

        configured = self.config.workspace.project_root.strip()
        if configured:
            return Path(configured).expanduser().resolve()

        # 当前文件通常位于 Neo-MoFox/plugins/local_pilot/plugin.py
        return Path(__file__).resolve().parents[2]

    def _resolve_desktop_dir(self) -> Path:
        """解析用户桌面目录。"""

        configured = self.config.workspace.desktop_dir.strip()
        if configured:
            return Path(configured).expanduser().resolve()
        return Path.home() / "Desktop"

    def _resolve_workspace_dir(self, project_root: Path) -> Path:
        """解析插件工作区目录。"""

        configured = self.config.workspace.workspace_dir.strip()
        if configured:
            return Path(configured).expanduser().resolve()
        return project_root / "data" / "workspace"

    def _path_text(self, path: Path) -> str:
        """统一输出为正斜杠路径，便于模型理解与跨平台配置。"""

        return path.as_posix()
