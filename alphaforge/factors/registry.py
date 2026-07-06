"""Factor registry."""

from dataclasses import dataclass, field

from alphaforge.factors.base import Factor
from alphaforge.factors.mean_reversion import MeanReversionFactor
from alphaforge.factors.momentum import MomentumFactor, MovingAverageTrendFactor
from alphaforge.factors.volatility import VolatilityFactor
from alphaforge.factors.volume import VolumeSurpriseFactor
from alphaforge.utils.errors import FactorNotFoundError


@dataclass
class FactorRegistry:
    """Registry for discoverable factor implementations."""

    _factors: dict[str, Factor] = field(default_factory=dict)

    def register(self, factor: Factor) -> None:
        self._factors[factor.name] = factor

    def get(self, name: str) -> Factor:
        try:
            return self._factors[name]
        except KeyError as exc:
            available = ", ".join(sorted(self._factors))
            raise FactorNotFoundError(f"Unknown factor '{name}'. Available: {available}") from exc

    def list_names(self) -> list[str]:
        return sorted(self._factors)

    def describe(self) -> list[dict[str, object]]:
        return [
            {
                "name": factor.name,
                "lookback": factor.lookback,
                "description": factor.description,
            }
            for factor in sorted(self._factors.values(), key=lambda item: item.name)
        ]


def default_registry() -> FactorRegistry:
    """Return the default factor registry."""

    registry = FactorRegistry()
    for factor in [
        MomentumFactor(20),
        MomentumFactor(60),
        MeanReversionFactor(5),
        VolatilityFactor(20),
        VolumeSurpriseFactor(20),
        MovingAverageTrendFactor(50),
    ]:
        registry.register(factor)
    return registry
