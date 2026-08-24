from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from importlib import import_module
from importlib.metadata import PackageNotFoundError, version
import platform
from typing import Any


BACKEND_NAME = "python-flint"
REQUIRED_PYTHON_FLINT_VERSION = "0.9.0"
REQUIRED_FLINT_VERSION = "3.6.0"
CAPABILITY_CONTRACT_VERSION = "ADR0005_D37_ARB_V1"
REQUIRED_CAPABILITIES = (
    "arb_real_ball",
    "acb_complex_ball",
    "enclosed_transcendentals",
    "arbitrary_precision",
    "observable_ball_radius",
    "acb_integral_analytic_callback",
)

_SUPPORTED_PLATFORMS = {
    ("Darwin", "arm64"): "macOS-arm64",
    ("Linux", "x86_64"): "Linux-x86_64",
    ("Linux", "aarch64"): "Linux-aarch64",
}


class ValidatedNumericsBackendError(RuntimeError):
    """The authoritative validated-numerics backend failed closed."""


@dataclass(frozen=True)
class ValidatedNumericsBackendFacts:
    backend_name: str
    python_flint_version: str
    flint_version: str
    python_version_contract: str
    platform_contract: str
    capability_contract_version: str
    capabilities: tuple[str, ...]


def _platform_contract() -> str:
    key = (platform.system(), platform.machine())
    try:
        return _SUPPORTED_PLATFORMS[key]
    except KeyError as exc:
        raise ValidatedNumericsBackendError(
            "authoritative validated numerics platform is unsupported"
        ) from exc


def _python_contract() -> str:
    implementation = platform.python_implementation()
    major, minor, _ = platform.python_version_tuple()
    if implementation != "CPython" or (major, minor) != ("3", "12"):
        raise ValidatedNumericsBackendError(
            "authoritative validated numerics requires CPython 3.12"
        )
    return "CPython 3.12"


def _require_attribute(owner: object, name: str, message: str) -> Any:
    value = getattr(owner, name, None)
    if value is None:
        raise ValidatedNumericsBackendError(message)
    return value


def _verify_capabilities(flint: object) -> None:
    arb = _require_attribute(
        flint,
        "arb",
        "Arb real ball capability is required",
    )
    acb = _require_attribute(
        flint,
        "acb",
        "ACB complex ball capability is required",
    )
    ctx = _require_attribute(
        flint,
        "ctx",
        "arbitrary precision context is required",
    )
    integral = getattr(acb, "integral", None)
    if not callable(integral):
        raise ValidatedNumericsBackendError(
            "validated integration capability is required"
        )
    workprec = getattr(ctx, "workprec", None)
    if not callable(workprec):
        raise ValidatedNumericsBackendError(
            "arbitrary precision capability is required"
        )

    try:
        original_precision = ctx.prec
        analytic_flags: list[bool] = []
        with workprec(128):
            if ctx.prec != 128:
                raise ValidatedNumericsBackendError(
                    "arbitrary precision context did not honor precision"
                )

            real_ball = arb(2).sqrt()
            transcendental_ball = arb("1/3").sin().sinh()
            radius = real_ball.rad()
            integrated = integral(
                lambda z, analytic: (
                    analytic_flags.append(bool(analytic))
                    or (-z * z).exp()
                ),
                0,
                1,
            )

            values = (
                real_ball,
                transcendental_ball,
                radius,
                integrated,
            )
            if any(
                not callable(getattr(value, "is_finite", None))
                or not value.is_finite()
                for value in values
            ):
                raise ValidatedNumericsBackendError(
                    "validated ball capability produced a non-finite result"
                )
            if not callable(getattr(real_ball, "rad", None)):
                raise ValidatedNumericsBackendError(
                    "observable ball radius capability is required"
                )
            if True not in analytic_flags:
                raise ValidatedNumericsBackendError(
                    "validated integration analytic callback is required"
                )

        if ctx.prec != original_precision:
            raise ValidatedNumericsBackendError(
                "precision context did not restore deterministically"
            )
    except ValidatedNumericsBackendError:
        raise
    except Exception as exc:
        raise ValidatedNumericsBackendError(
            "validated numerics capability inspection failed"
        ) from exc


def inspect_validated_numerics_backend(
    *,
    module_loader: Callable[[str], object] = import_module,
    distribution_version: Callable[[str], str] = version,
) -> ValidatedNumericsBackendFacts:
    """Verify and describe the sole authoritative numerical backend."""

    try:
        installed_version = distribution_version(BACKEND_NAME)
    except (PackageNotFoundError, ModuleNotFoundError) as exc:
        raise ValidatedNumericsBackendError(
            "python-flint is required for authoritative validated numerics"
        ) from exc
    except Exception as exc:
        raise ValidatedNumericsBackendError(
            "python-flint distribution inspection failed"
        ) from exc

    if installed_version != REQUIRED_PYTHON_FLINT_VERSION:
        raise ValidatedNumericsBackendError(
            "python-flint version must be 0.9.0"
        )

    try:
        flint = module_loader("flint")
    except (ImportError, ModuleNotFoundError) as exc:
        raise ValidatedNumericsBackendError(
            "python-flint is required for authoritative validated numerics"
        ) from exc
    except Exception as exc:
        raise ValidatedNumericsBackendError(
            "python-flint backend loading failed"
        ) from exc

    module_version = getattr(flint, "__version__", None)
    if module_version != installed_version:
        raise ValidatedNumericsBackendError(
            "python-flint module and distribution versions differ"
        )

    flint_version = getattr(flint, "__FLINT_VERSION__", None)
    if flint_version != REQUIRED_FLINT_VERSION:
        raise ValidatedNumericsBackendError(
            "bundled FLINT version must be 3.6.0"
        )

    python_contract = _python_contract()
    platform_contract = _platform_contract()
    _verify_capabilities(flint)

    return ValidatedNumericsBackendFacts(
        backend_name=BACKEND_NAME,
        python_flint_version=installed_version,
        flint_version=flint_version,
        python_version_contract=python_contract,
        platform_contract=platform_contract,
        capability_contract_version=CAPABILITY_CONTRACT_VERSION,
        capabilities=REQUIRED_CAPABILITIES,
    )


__all__ = (
    "REQUIRED_CAPABILITIES",
    "ValidatedNumericsBackendError",
    "ValidatedNumericsBackendFacts",
    "inspect_validated_numerics_backend",
)
