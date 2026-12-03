def _read_required_text(label, max_length):
    while True:
        value = input(f"{label}: ").strip()
        if not value:
            print(f"El campo {label.lower()} es obligatorio.")
        elif len(value) > max_length:
            print(f"El campo {label.lower()} no puede superar {max_length} caracteres.")
        else:
            return value