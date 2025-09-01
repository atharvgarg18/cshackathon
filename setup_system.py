"""
Advanced Fraud Detection System Setup
====================================

Complete setup script for the advanced fraud detection system.
Installs dependencies, validates installation, and provides demo options.
"""

import subprocess
import sys
import os
import json
from datetime import datetime

class SystemSetup:
    """Setup manager for the advanced fraud detection system."""
    
    def __init__(self):
        """Initialize the setup manager."""
        self.required_packages = [
            'pandas>=1.3.0',
            'numpy>=1.21.0',
            'scikit-learn>=1.0.0',
            'xgboost>=1.5.0',
            'lightgbm>=3.3.0',
            'tensorflow>=2.8.0',
            'streamlit>=1.15.0',
            'plotly>=5.0.0',
            'faker>=15.0.0',
            'seaborn>=0.11.0',
            'matplotlib>=3.5.0',
            'joblib>=1.1.0',
            'imbalanced-learn>=0.8.0',
            'tqdm>=4.62.0'
        ]
        
        self.optional_packages = [
            'jupyter>=1.0.0',
            'ipywidgets>=7.6.0',
            'nbformat>=5.0.0'
        ]
        
        self.setup_log = []
    
    def log_step(self, message, status="INFO"):
        """Log setup steps."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {status}: {message}"
        self.setup_log.append(log_entry)
        
        # Color coding for terminal output
        if status == "SUCCESS":
            print(f"✅ {message}")
        elif status == "WARNING":
            print(f"⚠️ {message}")
        elif status == "ERROR":
            print(f"❌ {message}")
        else:
            print(f"ℹ️ {message}")
    
    def check_python_version(self):
        """Check if Python version is compatible."""
        self.log_step("Checking Python version...")
        
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            self.log_step(
                f"Python {version.major}.{version.minor} detected. Python 3.8+ required.",
                "ERROR"
            )
            return False
        
        self.log_step(
            f"Python {version.major}.{version.minor}.{version.micro} detected - Compatible!",
            "SUCCESS"
        )
        return True
    
    def install_package(self, package):
        """Install a single package."""
        try:
            self.log_step(f"Installing {package}...")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package],
                capture_output=True,
                text=True,
                check=True
            )
            self.log_step(f"Successfully installed {package}", "SUCCESS")
            return True
        except subprocess.CalledProcessError as e:
            self.log_step(f"Failed to install {package}: {e.stderr}", "ERROR")
            return False
    
    def install_required_packages(self):
        """Install all required packages."""
        self.log_step("Installing required packages...")
        
        success_count = 0
        for package in self.required_packages:
            if self.install_package(package):
                success_count += 1
        
        if success_count == len(self.required_packages):
            self.log_step("All required packages installed successfully!", "SUCCESS")
            return True
        else:
            self.log_step(
                f"Only {success_count}/{len(self.required_packages)} packages installed successfully",
                "WARNING"
            )
            return False
    
    def install_optional_packages(self):
        """Install optional packages."""
        self.log_step("Installing optional packages (for Jupyter support)...")
        
        for package in self.optional_packages:
            self.install_package(package)  # Don't fail on optional packages
    
    def create_directory_structure(self):
        """Create the required directory structure."""
        self.log_step("Creating directory structure...")
        
        directories = [
            'src',
            'models',
            'data',
            'dashboard',
            'notebooks',
            'test_results',
            'logs'
        ]
        
        for directory in directories:
            try:
                os.makedirs(directory, exist_ok=True)
                self.log_step(f"Created/verified directory: {directory}", "SUCCESS")
            except Exception as e:
                self.log_step(f"Failed to create directory {directory}: {e}", "ERROR")
    
    def validate_installation(self):
        """Validate that all packages are properly installed."""
        self.log_step("Validating installation...")
        
        validation_script = '''
import sys
import warnings
warnings.filterwarnings("ignore")

packages_to_test = [
    ("pandas", "pd"),
    ("numpy", "np"),
    ("sklearn", "sklearn"),
    ("xgboost", "xgb"),
    ("lightgbm", "lgb"),
    ("tensorflow", "tf"),
    ("streamlit", "st"),
    ("plotly", "plotly"),
    ("faker", "Faker"),
    ("matplotlib", "plt"),
    ("seaborn", "sns"),
    ("joblib", "joblib"),
    ("imblearn", "imblearn")
]

failed_imports = []
successful_imports = []

for package_name, import_alias in packages_to_test:
    try:
        if package_name == "sklearn":
            import sklearn
        elif package_name == "matplotlib":
            import matplotlib.pyplot as plt
        elif package_name == "imblearn":
            import imblearn
        else:
            exec(f"import {package_name}")
        successful_imports.append(package_name)
    except ImportError as e:
        failed_imports.append((package_name, str(e)))

print(f"SUCCESS:{len(successful_imports)}")
print(f"FAILED:{len(failed_imports)}")
for package, error in failed_imports:
    print(f"FAILED_PACKAGE:{package}:{error}")
'''
        
        try:
            result = subprocess.run(
                [sys.executable, "-c", validation_script],
                capture_output=True,
                text=True,
                check=True
            )
            
            lines = result.stdout.strip().split('\n')
            success_count = 0
            failed_count = 0
            failed_packages = []
            
            for line in lines:
                if line.startswith("SUCCESS:"):
                    success_count = int(line.split(":")[1])
                elif line.startswith("FAILED:"):
                    failed_count = int(line.split(":")[1])
                elif line.startswith("FAILED_PACKAGE:"):
                    parts = line.split(":", 2)
                    failed_packages.append(parts[1])
            
            if failed_count == 0:
                self.log_step(f"All {success_count} packages validated successfully!", "SUCCESS")
                return True
            else:
                self.log_step(
                    f"Validation complete: {success_count} successful, {failed_count} failed",
                    "WARNING"
                )
                for package in failed_packages:
                    self.log_step(f"Failed package: {package}", "ERROR")
                return False
                
        except subprocess.CalledProcessError as e:
            self.log_step(f"Validation failed: {e.stderr}", "ERROR")
            return False
    
    def run_quick_test(self):
        """Run a quick functionality test."""
        self.log_step("Running quick system test...")
        
        test_script = '''
import sys
import os
sys.path.append("src")

try:
    from advanced_data_generator import AdvancedDataGenerator
    from advanced_feature_engineering import AdvancedFeatureEngineer
    
    # Test data generation
    generator = AdvancedDataGenerator(seed=42)
    data = generator.generate_advanced_transactions(num_transactions=100)
    
    # Test feature engineering
    feature_engineer = AdvancedFeatureEngineer()
    features = feature_engineer.create_advanced_features(data)
    
    print(f"TEST_SUCCESS:Generated {len(data)} transactions with {len(features.columns)} features")
    
except Exception as e:
    print(f"TEST_FAILED:{str(e)}")
'''
        
        try:
            result = subprocess.run(
                [sys.executable, "-c", test_script],
                capture_output=True,
                text=True,
                cwd=os.getcwd()
            )
            
            if "TEST_SUCCESS" in result.stdout:
                self.log_step("Quick test passed - System is functional!", "SUCCESS")
                return True
            else:
                self.log_step(f"Quick test failed: {result.stderr}", "ERROR")
                return False
                
        except Exception as e:
            self.log_step(f"Could not run quick test: {e}", "WARNING")
            return False
    
    def save_setup_log(self):
        """Save the setup log to a file."""
        log_data = {
            'setup_timestamp': datetime.now().isoformat(),
            'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            'required_packages': self.required_packages,
            'optional_packages': self.optional_packages,
            'setup_log': self.setup_log
        }
        
        os.makedirs('logs', exist_ok=True)
        log_file = f"logs/setup_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(log_file, 'w') as f:
                json.dump(log_data, f, indent=2)
            self.log_step(f"Setup log saved to: {log_file}", "SUCCESS")
        except Exception as e:
            self.log_step(f"Failed to save setup log: {e}", "WARNING")
    
    def run_complete_setup(self):
        """Run the complete setup process."""
        print("🚀 Advanced Fraud Detection System Setup")
        print("=" * 50)
        print()
        
        success = True
        
        # Check Python version
        if not self.check_python_version():
            success = False
        
        # Create directory structure
        self.create_directory_structure()
        
        # Install packages
        if not self.install_required_packages():
            success = False
        
        # Install optional packages
        self.install_optional_packages()
        
        # Validate installation
        if not self.validate_installation():
            success = False
        
        # Run quick test
        if not self.run_quick_test():
            success = False
        
        # Save setup log
        self.save_setup_log()
        
        print("\n" + "=" * 50)
        if success:
            print("🎉 Setup completed successfully!")
            print("\nNext steps:")
            print("1. Run: python test_system.py (to run comprehensive tests)")
            print("2. Run: streamlit run dashboard/advanced_fraud_dashboard.py (to start dashboard)")
            print("3. Run: python advanced_fraud_system.py --demo (to run full demo)")
        else:
            print("⚠️ Setup completed with issues!")
            print("Please check the error messages above and resolve any issues.")
        
        return success

def main():
    """Main setup execution."""
    setup_manager = SystemSetup()
    setup_manager.run_complete_setup()

if __name__ == "__main__":
    main()
