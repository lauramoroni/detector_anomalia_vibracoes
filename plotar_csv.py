#!/usr/bin/env python3
"""Gera gráficos de linha (aceleração X, Y, Z vs tempo) a partir de arquivos CSV."""

import argparse
from pathlib import Path
import sys
import pandas as pd


def plotar_arquivo(
    caminho_csv: Path,
    dir_saida: Path | None,
    separado: bool = False,
    escala_y: tuple[float, float] | None = None,
    dpi: int = 150,
    mostrar: bool = False,
) -> Path | None:
    import matplotlib.pyplot as plt

    df = pd.read_csv(caminho_csv)
    if df.empty:
        print(f"[Ignorado] Arquivo vazio: {caminho_csv.name}")
        return None

    colunas = set(df.columns)
    formato_acel = {"tempo_ms", "x", "y", "z"}.issubset(colunas)

    if formato_acel:
        eixo_x = df["tempo_ms"] / 1000.0
        rotulo_x = "Tempo (s)"
        series = [
            ("x", "Eixo X", "#1f77b4"),
            ("y", "Eixo Y", "#ff7f0e"),
            ("z", "Eixo Z", "#2ca02c"),
        ]
        rotulo_y = "Aceleração (g)"
    else:
        colunas_num = df.select_dtypes(include="number").columns.tolist()
        if not colunas_num:
            print(f"[Ignorado] Sem colunas numéricas: {caminho_csv.name}")
            return None
        if len(colunas_num) >= 2:
            eixo_x = df[colunas_num[0]]
            rotulo_x = colunas_num[0]
            cols_y = colunas_num[1:]
        else:
            eixo_x = df.index
            rotulo_x = "Amostra"
            cols_y = colunas_num
        series = [(c, c, None) for c in cols_y]
        rotulo_y = "Valor"

    titulo = caminho_csv.stem

    if separado:
        fig, axes = plt.subplots(
            len(series), 1, figsize=(12, 3.0 * len(series)), sharex=True
        )
        if len(series) == 1:
            axes = [axes]

        for ax, (col, rotulo, cor) in zip(axes, series):
            ax.plot(eixo_x, df[col], label=rotulo, color=cor, linewidth=0.9)
            ax.set_ylabel(f"{rotulo}\n({rotulo_y})" if formato_acel else rotulo)
            ax.grid(True, linestyle="--", alpha=0.4)
            ax.legend(loc="upper right")
            if escala_y is not None:
                ax.set_ylim(escala_y)

        axes[-1].set_xlabel(rotulo_x)
        fig.suptitle(titulo, fontsize=13, fontweight="bold")
        fig.tight_layout()
    else:
        fig, ax = plt.subplots(figsize=(12, 5))
        for col, rotulo, cor in series:
            ax.plot(eixo_x, df[col], label=rotulo, color=cor, linewidth=0.9, alpha=0.9)

        ax.set_title(titulo, fontsize=13, fontweight="bold")
        ax.set_xlabel(rotulo_x)
        ax.set_ylabel(rotulo_y)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend(loc="upper right")
        if escala_y is not None:
            ax.set_ylim(escala_y)
        fig.tight_layout()

    caminho_salvo = None
    if dir_saida is not None:
        dir_saida.mkdir(parents=True, exist_ok=True)
        sufixo = "_separado" if separado else ""
        caminho_salvo = dir_saida / f"{caminho_csv.stem}{sufixo}.png"
        fig.savefig(caminho_salvo, dpi=dpi)

    if mostrar:
        plt.show()
    else:
        plt.close(fig)

    return caminho_salvo


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Plota gráficos de linha a partir de arquivos CSV do acelerômetro."
    )
    parser.add_argument(
        "arquivos",
        nargs="*",
        help="Arquivos CSV para plotar (padrão: todos os *.csv na pasta atual).",
    )
    parser.add_argument(
        "-o",
        "--saida",
        default="graficos",
        help="Pasta onde os PNGs serão salvos (padrão: graficos).",
    )
    parser.add_argument(
        "--separado",
        action="store_true",
        help="Plota cada eixo (X, Y, Z) em um subgráfico separado.",
    )
    parser.add_argument(
        "--escala-y",
        nargs=2,
        type=float,
        metavar=("MIN", "MAX"),
        help="Fixa os limites do eixo Y (ex.: --escala-y -5 5).",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=150,
        help="Resolução das imagens salvas em DPI (padrão: 150).",
    )
    parser.add_argument(
        "--mostrar",
        action="store_true",
        help="Exibe os gráficos em janelas interativas.",
    )
    parser.add_argument(
        "--nao-salvar",
        action="store_true",
        help="Não salva arquivos PNG (útil junto com --mostrar).",
    )

    args = parser.parse_args()

    if args.nao_salvar and not args.mostrar:
        print("Erro: --nao-salvar requer --mostrar.", file=sys.stderr)
        return 1

    if not args.mostrar:
        import matplotlib

        matplotlib.use("Agg")

    if args.arquivos:
        arquivos = [Path(a) for a in args.arquivos]
    else:
        arquivos = sorted(Path(".").glob("*.csv"))

    if not arquivos:
        print("Nenhum arquivo CSV encontrado.", file=sys.stderr)
        return 1

    dir_saida = None if args.nao_salvar else Path(args.saida)
    escala_y = tuple(args.escala_y) if args.escala_y else None

    gerados = 0
    for caminho in arquivos:
        if not caminho.exists():
            print(f"[Erro] Arquivo não encontrado: {caminho}", file=sys.stderr)
            continue
        salvo = plotar_arquivo(
            caminho_csv=caminho,
            dir_saida=dir_saida,
            separado=args.separado,
            escala_y=escala_y,
            dpi=args.dpi,
            mostrar=args.mostrar,
        )
        if salvo is not None:
            print(f"Salvo: {salvo}")
            gerados += 1
        elif args.mostrar:
            gerados += 1

    print(f"\nConcluído: {gerados} gráfico(s) gerado(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
