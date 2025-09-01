"""Quick test to check real-world data generator columns"""

from real_world_data_generator import RealWorldDataGenerator

# Generate small sample
gen = RealWorldDataGenerator()
data = gen.generate_realistic_transactions(5)

print("📊 Generated columns:")
for col in data.columns:
    print(f"  - {col}")

print(f"\n📋 Sample data shape: {data.shape}")
print("\n🔍 First few rows:")
print(data.head())
