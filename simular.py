"""Avalia controles defensivos sobre eventos fictícios, sem acesso à rede."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Evento:
    segundo: int
    servico: str
    conta: str
    origem: str
    resultado: str


def avaliar(eventos):
    """Conta falhas anteriores na janela móvel (t-60, t]."""
    falhas = []
    for evento in eventos:
        falhas = [item for item in falhas if item.segundo > evento.segundo - 60]
        mesmo_servico = [item for item in falhas if item.servico == evento.servico]
        por_conta = sum(item.conta == evento.conta for item in mesmo_servico)
        contas_por_origem = {
            item.conta for item in mesmo_servico if item.origem == evento.origem
        }
        if por_conta >= 3:
            yield "restrição temporária por conta"
            continue
        if evento.resultado == "falha":
            falhas.append(evento)
            contas_por_origem.add(evento.conta)
            if len(contas_por_origem) >= 3:
                yield "falha com alerta de múltiplas contas"
                continue
        yield evento.resultado


def main():
    ftp = (
        Evento(0, "FTP", "conta-a", "origem-a", "falha"),
        Evento(5, "FTP", "conta-a", "origem-a", "falha"),
        Evento(10, "FTP", "conta-a", "origem-a", "falha"),
        Evento(15, "FTP", "conta-a", "origem-a", "sucesso"),
        Evento(75, "FTP", "conta-a", "origem-a", "sucesso"),
    )
    web = (
        Evento(0, "Web", "conta-b", "origem-a", "falha"),
        Evento(1, "Web", "conta-b", "origem-a", "falha"),
        Evento(2, "Web", "conta-b", "origem-a", "falha"),
        Evento(3, "Web", "conta-b", "origem-a", "falha"),
    )
    smb = (
        Evento(0, "SMB", "conta-a", "origem-a", "falha"),
        Evento(5, "SMB", "conta-b", "origem-a", "falha"),
        Evento(10, "SMB", "conta-c", "origem-a", "falha"),
    )
    restricao = "restrição temporária por conta"
    cenarios = (
        ("FTP", ftp, ["falha"] * 3 + [restricao, "sucesso"]),
        ("Web", web, ["falha"] * 3 + [restricao]),
        ("SMB", smb, ["falha", "falha", "falha com alerta de múltiplas contas"]),
    )
    for nome, eventos, esperado in cenarios:
        resultados = list(avaliar(eventos))
        if resultados != esperado:
            raise AssertionError(f"{nome}: esperado {esperado}, obtido {resultados}")
        print(f"\n{nome}")
        for evento, resultado in zip(eventos, resultados):
            print(f"{evento.segundo:>2}s | {evento.conta} | {evento.resultado} -> {resultado}")
    print("\n3 cenários verificados.")


if __name__ == "__main__":
    main()
