from utils.data_loader import load_trafico, load_bicis, load_zonas_verdes

print("=== TRÁFICO ===")
df = load_trafico()
print(f"Filas: {len(df)}")
print(df.columns.tolist())
print(df.head(2))

print("\n=== BICIS ===")
df2 = load_bicis()
print(f"Filas: {len(df2)}")
print(df2.head(2))

print("\n=== ZONAS VERDES ===")
df3 = load_zonas_verdes()
print(f"Filas: {len(df3)}")
print(df3.columns.tolist())