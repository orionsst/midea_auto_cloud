from homeassistant.components.button import ButtonEntity
from homeassistant.const import Platform
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .core.logger import MideaLogger
from .midea_entity import MideaEntity
from .platform_setup import async_setup_platform_entities


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up button entities for Midea devices."""
    await async_setup_platform_entities(
        hass,
        config_entry,
        async_add_entities,
        Platform.BUTTON,
        lambda coordinator, device, manufacturer, rationale, entity_key, ecfg: MideaButtonEntity(
            coordinator, device, manufacturer, rationale, entity_key, ecfg
        ),
    )


class MideaButtonEntity(MideaEntity, ButtonEntity):
    """Midea button entity."""

    def __init__(self, coordinator, device, manufacturer, rationale, entity_key, config):
        super().__init__(
            coordinator,
            device.device_id,
            device.device_name,
            f"T0x{device.device_type:02X}",
            device.sn,
            device.sn8,
            device.model,
            entity_key,
            device=device,
            manufacturer=manufacturer,
            rationale=rationale,
            config=config,
        )

    def _resolve_staged_value(self, value):
        """Resolve ``{staged:key}`` / ``{staged:key:hour}`` / ``{staged:key:minute}``.

        Reads from this device's local_only staging store. ``:hour``/``:minute``
        split a total-minutes value into the time/hour pair the protocol needs.
        Missing staged values raise instead of sending a broken command.
        """
        if not isinstance(value, str):
            return value
        inner = value.strip()
        if not (inner.startswith("{staged:") and inner.endswith("}")):
            return value
        parts = inner[8:-1].split(":")
        key = parts[0]
        part = parts[1] if len(parts) > 1 else None
        staged = self._staged_store().get(key)
        if staged is None:
            raise HomeAssistantError(
                f"Staged value '{key}' is not set yet — set it before pressing this button"
            )
        if part is None:
            return staged
        try:
            number = int(staged)
        except (TypeError, ValueError):
            raise HomeAssistantError(
                f"Staged value '{key}' is not numeric, cannot apply :{part}"
            )
        if part == "hour":
            return number // 60
        if part == "minute":
            return number % 60
        return staged

    async def async_press(self) -> None:
        """Handle the button press."""
        # 从配置中获取要执行的命令或操作
        command = self._config.get("command")
        attribute = self._config.get("attribute", self._entity_key)
        value = self._config.get("value")
        
        # 判断是否为中央空调设备（T0x21）
        is_central_ac = self._device.device_type == 0x21 if self._device else False
        
        if command:
            # 如果配置中指定了命令，执行该命令
            if isinstance(command, dict):
                # 如果是字典，可能需要发送多个属性；先解析 {staged:...} 暂存引用
                resolved = {key: self._resolve_staged_value(val) for key, val in command.items()}
                await self.async_set_attributes(resolved)
            elif isinstance(command, str):
                # 如果是字符串，可能是特殊命令类型
                await self._async_execute_command(command)
        elif value is not None:
            # 如果配置中指定了值，设置该属性值
            await self.async_set_attribute(attribute, value)
        else:
            # 默认行为：如果没有指定命令或值，记录警告
            MideaLogger.warning(
                f"Button {self._entity_key} has no command or value configured"
            )

    async def _async_execute_command(self, command: str) -> None:
        """Execute a special command."""
        # 这里可以处理特殊的命令类型
        # 例如：重启、重置、测试等
        if command == "reset" or command == "restart":
            # 可以在这里实现重置或重启逻辑
            MideaLogger.debug(f"Executing {command} command for button {self._entity_key}")
        else:
            # 对于其他命令，可以通过 coordinator 发送
            await self.coordinator.async_send_command(0, command)

