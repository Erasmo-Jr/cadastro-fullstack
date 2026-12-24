import math

def validar_altura(altura):
    if altura < 0.3 or altura > 3:
        return None
    # Arredonda para duas casas decimais usando round()
    return round(altura, 2)