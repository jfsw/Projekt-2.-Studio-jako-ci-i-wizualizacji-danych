from pathlib import Path
from src.session import DataSession

if __name__ == "__main__":
    # 1 Load dataset
    file_path = Path("data/california_housing_projekt2.csv")
    print(f"Wczytywanie pliku: {file_path}")
    
    session = DataSession.from_csv(file_path)
    
    print("\n--- PROFIL PRZED CZYSZCZENIEM ---")
    print(session.profile())
    
    # 2 Execute cleaning operations 
    session.drop_exact_duplicates()
    
    # handle missing values on a numeric column (e.g., 'MedInc' or similar)
    target_col = session.current.select_dtypes(include="number").columns[0]
    session.handle_missing_values(target_col, strategy="median")
    
    # apply IQR or range checks safely with user validation/logging
    session.apply_range_rule(target_col, min_val=0, action="drop")
    
    print("\n--- PROFIL PO CZYSZCZENIU ---")
    print(session.profile())
    
    print("\n--- DZIENNIK ZMIAN (AUDIT LOG) ---")
    for entry in session.audit_log:
        print(f"- {entry}")
        
    # 3 Export cleaned dataset
    output_path = Path("results/lab6/cleaned.csv")
    session.current.to_csv(output_path, index=False)
    print(f"\nZapisano oczyszczone dane do: {output_path.resolve()}")