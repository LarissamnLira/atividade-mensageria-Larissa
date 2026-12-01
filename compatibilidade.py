"""
Regra de negocio do Rota Vital: compatibilidade sanguinea ABO/Rh (hemacias).
Mesma regra que nasceu de testes na Parte 1 (TDD) e foi usada na Atividade 1
(serverless). Aqui ela e reaproveitada pelo consumidor da fila.
"""

TIPOS_VALIDOS = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}


def _grupo_abo(tipo):
    return tipo.rstrip("+-")


def _is_positivo(tipo):
    return tipo.endswith("+")


def compativel(doador, receptor):
    if doador not in TIPOS_VALIDOS or receptor not in TIPOS_VALIDOS:
        raise ValueError("tipo sanguineo invalido: %r -> %r" % (doador, receptor))
    abo_doador = _grupo_abo(doador)
    abo_receptor = _grupo_abo(receptor)
    abo_ok = {
        "O": True,                                 # doador universal (ABO)
        "A": abo_receptor in ("A", "AB"),
        "B": abo_receptor in ("B", "AB"),
        "AB": abo_receptor == "AB",                # AB so doa para AB
    }[abo_doador]
    rh_ok = not (_is_positivo(doador) and not _is_positivo(receptor))  # Rh+ nao doa p/ Rh-
    return abo_ok and rh_ok
