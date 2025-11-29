"""Dependency installer tool for runtime package installation."""
import logging
import subprocess
import sys
from typing import List, Optional

logger = logging.getLogger(__name__)


class DependencyInstaller:
    """Installs Python packages at runtime."""
    
    def __init__(self, use_uv: bool = True):
        """
        Initialize the dependency installer.
        
        Args:
            use_uv: If True, use 'uv' package manager, otherwise use 'pip'
        """
        self.use_uv = use_uv
        self.installed_packages: set = set()
    
    def install(self, package: str, version: Optional[str] = None) -> bool:
        """
        Install a Python package.
        
        Args:
            package: Package name (e.g., 'pandas', 'numpy')
            version: Optional version specifier (e.g., '==1.0.0', '>=2.0.0')
            
        Returns:
            True if installation succeeded, False otherwise
        """
        if version:
            package_spec = f"{package}{version}"
        else:
            package_spec = package
        
        # Skip if already installed
        if package_spec in self.installed_packages:
            logger.info(f"Package {package_spec} already installed, skipping")
            return True
        
        try:
            logger.info(f"Installing package: {package_spec}")
            
            if self.use_uv:
                # Try uv first
                try:
                    result = subprocess.run(
                        [sys.executable, "-m", "uv", "pip", "install", package_spec],
                        capture_output=True,
                        text=True,
                        timeout=120,
                        check=True
                    )
                    logger.info(f"Successfully installed {package_spec} using uv")
                    self.installed_packages.add(package_spec)
                    return True
                except (subprocess.CalledProcessError, FileNotFoundError):
                    logger.warning("uv not available, falling back to pip")
                    # Fall through to pip
            
            # Use pip as fallback
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package_spec],
                capture_output=True,
                text=True,
                timeout=120,
                check=True
            )
            logger.info(f"Successfully installed {package_spec} using pip")
            self.installed_packages.add(package_spec)
            return True
            
        except subprocess.TimeoutExpired:
            logger.error(f"Timeout installing {package_spec}")
            return False
        except subprocess.CalledProcessError as e:
            logger.error(f"Error installing {package_spec}: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error installing {package_spec}: {str(e)}")
            return False
    
    def install_multiple(self, packages: List[str]) -> bool:
        """
        Install multiple packages.
        
        Args:
            packages: List of package specifications
            
        Returns:
            True if all installations succeeded, False otherwise
        """
        success = True
        for package in packages:
            if not self.install(package):
                success = False
        return success


# Global installer instance
_installer: Optional[DependencyInstaller] = None


def get_installer() -> DependencyInstaller:
    """Get or create the global installer instance."""
    global _installer
    if _installer is None:
        _installer = DependencyInstaller()
    return _installer


def install_package(package: str, version: Optional[str] = None) -> bool:
    """Convenience function to install a package."""
    installer = get_installer()
    return installer.install(package, version)


