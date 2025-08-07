try:
    from importlib.metadata import version
    __version__ = version("c2pa-python")
except ImportError:
    __version__ = "unknown"

from .c2pa import (
    Builder,
    C2paError,
    Reader,
    C2paSigningAlg,
    C2paSignerInfo,
    Signer,
    Stream,
    sdk_version,
    read_ingredient_file
)  # NOQA

# Import MP4 fix utilities
try:
    from .mp4_fix import (
        BadBMFFError,
        sign_mp4_with_fix,
        validate_mp4_structure,
        diagnose_mp4_file
    )
    _MP4_FIX_AVAILABLE = True
except ImportError:
    _MP4_FIX_AVAILABLE = False

# Re-export C2paError and its subclasses
__all__ = [
    'Builder',
    'C2paError',
    'Reader',
    'C2paSigningAlg',
    'C2paSignerInfo',
    'Signer',
    'Stream',
    'sdk_version',
    'read_ingredient_file'
]

# Add MP4 fix utilities if available
if _MP4_FIX_AVAILABLE:
    __all__.extend([
        'BadBMFFError',
        'sign_mp4_with_fix',
        'validate_mp4_structure',
        'diagnose_mp4_file'
    ])
