import json
import hashlib
import getpass

AUTH_FILE = 'auth.json'
DATA_FILE = 'data.json'


def hash_passkey(passkey: str) -> str:
    return hashlib.sha256(passkey.encode()).hexdigest()

def load_auth() -> dict:
    try:
        with open(AUTH_FILE, 'r') as auth_file:
            return json.load(auth_file)
    except FileNotFoundError:
        return {}

def save_auth(auth_data: dict):
    with open(AUTH_FILE, 'w') as auth_file:
        json.dump(auth_data, auth_file)

def setup_passkey():
    print("Create your passkey:")
    while True:
        password_input = getpass.getpass("Enter a passkey   : ").strip()
        password_confirm = getpass.getpass("Confirm passkey   : ").strip()
        
        if password_input and password_input == password_confirm:
            save_auth({"passkey": hash_passkey(password_input)})
            print("Passkey created successfully!\n")
            return
        print("Passkeys don't match or are empty. Try again.\n")

def login() -> bool:
    auth_data = load_auth()
    if not auth_data:
        print("No passkey found. Setting up for the first time.")
        setup_passkey()
        auth_data = load_auth()

    print("\n" + "=" * 35)
    print("    PATIENT MANAGEMENT SYSTEM LOGIN")
    print("=" * 35)

    max_attempts = 3
    for attempt in range(max_attempts):
        passkey = getpass.getpass("Enter passkey: ").strip()
        if hash_passkey(passkey) == auth_data.get("passkey"):
            print("Login successful!\n")
            return True
            
        remaining_attempts = (max_attempts - 1) - attempt
        if remaining_attempts:
            print(f"Wrong passkey. {remaining_attempts} attempt(s) left.\n")

    print("Too many failed attempts. Exiting.")
    return False


def load_patients() -> dict:
    try:
        with open(DATA_FILE, 'r') as data_file:
            return json.load(data_file)
    except FileNotFoundError:
        return {}

def save_patients(patients_records: dict):
    with open(DATA_FILE, 'w') as data_file:
        json.dump(patients_records, data_file, indent=2)

def add_patient(patients_records: dict):
    print("\n── Add Patient ──")
    name    = input("Name         : ").strip()
    age     = input("Age          : ").strip()
    contact = input("Contact      : ").strip()

    if not name:
        print("Name is required.")
        return

    print("Enter prescriptions (leave blank to stop):")
    prescriptions_list = []
    while True:
        current_prescription = input(f"  Prescription {len(prescriptions_list) + 1}: ").strip()
        if not current_prescription:
            break
        prescriptions_list.append(current_prescription)

   
    if patients_records:
        patient_id = str(max(int(key) for key in patients_records.keys()) + 1)
    else:
        patient_id = "1"

    patients_records[patient_id] = {
        "name": name, 
        "age": age, 
        "contact": contact, 
        "prescriptions": prescriptions_list
    }
    save_patients(patients_records)
    print(f"Patient added (ID: {patient_id})\n")

def list_patients(patients_records: dict):
    print("\n── Patient List ──")
    if not patients_records:
        print("No patients found.\n")
        return
    for patient_id, patient_info in patients_records.items():
        print(f"[{patient_id}] {patient_info['name']} | Age: {patient_info['age']} | Contact: {patient_info['contact']}")
    print()

def search_patient(patients_records: dict):
    print("\n── Search Patient ──")
    patient_id = input("Enter patient ID: ").strip()
    patient = patients_records.get(patient_id)
    if not patient:
        print("Patient not found.\n")
        return
        
    print(f"\n  ID      : {patient_id}")
    print(f"  Name    : {patient['name']}")
    print(f"  Age     : {patient['age']}")
    print(f"  Contact : {patient['contact']}")
    
    prescriptions_list = patient.get('prescriptions', [])
    print(f"  Prescriptions ({len(prescriptions_list)}):")
    if prescriptions_list:
        for index, prescription in enumerate(prescriptions_list, 1):
            print(f"    [{index}] {prescription}")
    else:
        print("    None")
    print()

def update_patient(patients_records: dict):
    print("\n── Update Patient ──")
    patient_id = input("Enter patient ID: ").strip()
    patient = patients_records.get(patient_id)
    if not patient:
        print("Patient not found.\n")
        return

    print("Leave blank to keep current value.")
    for field in ["name", "age", "contact"]:
        new_value = input(f"  {field.capitalize()} [{patient[field]}]: ").strip()
        if new_value:
            patient[field] = new_value

    
    while True:
        prescriptions_list = patient['prescriptions']
        print(f"\n  Prescriptions ({len(prescriptions_list)}):")
        if prescriptions_list:
            for index, prescription in enumerate(prescriptions_list, 1):
                print(f"    [{index}] {prescription}")
        else:
            print("    None")
        print("  a) Add   e) Edit   d) Delete   done) Finish")
        action = input("  Prescription action: ").strip().lower()

        if action == 'done':
            break

        elif action == 'a':
            new_prescription = input("  New prescription: ").strip()
            if new_prescription:
                prescriptions_list.append(new_prescription)
                print("  Prescription added.")

        elif action == 'e':
            if not prescriptions_list:
                print("  No prescriptions to edit.")
                continue
            try:
                target_index = int(input("  Enter number to edit: ").strip()) - 1
                if not 0 <= target_index < len(prescriptions_list):
                    raise ValueError
            except ValueError:
                print("  Invalid number.")
                continue
            updated_prescription = input(f"  New value [{prescriptions_list[target_index]}]: ").strip()
            if updated_prescription:
                prescriptions_list[target_index] = updated_prescription
                print("  Prescription updated.")

        elif action == 'd':
            if not prescriptions_list:
                print("  No prescriptions to delete.")
                continue
            try:
                target_index = int(input("  Enter number to delete: ").strip()) - 1
                if not 0 <= target_index < len(prescriptions_list):
                    raise ValueError
            except ValueError:
                print("  Invalid number.")
                continue
            confirm_delete = input(f"  Delete '{prescriptions_list[target_index]}'? (y/n): ").strip().lower()
            if confirm_delete == 'y':
                prescriptions_list.pop(target_index)
                print("  Prescription deleted.")

        else:
            print("  Invalid action.")

    save_patients(patients_records)
    print("Patient updated.\n")

def delete_patient(patients_records: dict):
    print("\n── Delete Patient ──")
    patient_id = input("Enter patient ID: ").strip()
    if patient_id not in patients_records:
        print("Patient not found.\n")
        return
        
    confirm_delete = input(f"Delete '{patients_records[patient_id]['name']}'? (y/n): ").strip().lower()
    if confirm_delete == 'y':
        del patients_records[patient_id]
        save_patients(patients_records)
        print("Patient deleted.\n")
    else:
        print("Cancelled.\n")


if not login():
    exit()

patients_database = load_patients()

while True:
    print("-" * 35)
    print("PATIENT MANAGEMENT SYSTEM")
    print("=" * 35)
    print("  1 Search   2 Add   3 Update")
    print("  4 Delete   5 View all   0 Exit")
    print("=" * 35)

    menu_choice = input("ENTER YOUR CHOICE : ").strip()

    if menu_choice == "1":
        search_patient(patients_database)
    elif menu_choice == "2":
        add_patient(patients_database)
    elif menu_choice == "3":
        update_patient(patients_database)
    elif menu_choice == "4":
        delete_patient(patients_database)
    elif menu_choice == "5":
        list_patients(patients_database)
    elif menu_choice == "0":
        print("GOODBYE!")
        break
    else:
        print("INVALID CHOICE!")