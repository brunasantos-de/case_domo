# =============================================================================
# DataQuality.py
#
# Classe de validação de qualidade dos dados pré e pós ingestão.
#
# Responsável por garantir a confiabilidade dos dados antes de carregá-los
# no DuckDB. Acumula os resultados de cada check e gera um relatório
# consolidado ao final.
#
# Checks disponíveis:
#   - check_nulls: verifica valores nulos em colunas obrigatórias
#   - check_unique: verifica duplicatas em colunas que devem ser únicas
#   - check_accepted_values: valida domínio de valores esperados
#   - check_range: valida se valores numéricos estão dentro de um intervalo
#
# O parâmetro `warn_only=True` permite registrar o problema sem bloquear
# a ingestão — útil para anomalias conhecidas que serão tratadas no dbt.
#
# Autor: Bruna Santos
# =============================================================================

from dataclasses import dataclass
from typing import Any
import polars as pl
import traceback


@dataclass
class CheckResult:
    check: str
    status: str   # "OK" | "WARN" | "FAIL"
    detail: str = ""


class DataQuality:

    def __init__(self, df: pl.DataFrame, table_name: str):
        try:
            self.df = df
            self.table_name = table_name
            self.results: list[CheckResult] = []
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    # ── Checks ────────────────────────────────────────────────────────────────

    def check_nulls(self, columns: list[str], warn_only: bool = False) -> None:
        try:
            for col in columns:
                if col not in self.df.columns:
                    self._add(f"null:{col}", "FAIL", f"Coluna '{col}' nao encontrada")
                    continue
                n = self.df[col].is_null().sum()
                status = "OK" if n == 0 else ("WARN" if warn_only else "FAIL")
                self._add(f"null:{col}", status, f"{n} nulos encontrados")
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    def check_unique(self, column: str, warn_only: bool = False) -> None:
        try:
            if column not in self.df.columns:
                self._add(f"unique:{column}", "FAIL", f"Coluna '{column}' nao encontrada")
                return
            n = self.df[column].is_duplicated().sum()
            status = "OK" if n == 0 else ("WARN" if warn_only else "FAIL")
            self._add(f"unique:{column}", status, f"{n} duplicatas encontradas")
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    def check_accepted_values(self, column: str, accepted: list[Any], warn_only: bool = False) -> None:
        try:
            if column not in self.df.columns:
                self._add(f"accepted:{column}", "FAIL", f"Coluna '{column}' nao encontrada")
                return
            invalids = self.df.filter(~pl.col(column).is_in(accepted))[column].drop_nulls()
            n = len(invalids)
            status = "OK" if n == 0 else ("WARN" if warn_only else "FAIL")
            detail = f"{n} valores fora do esperado: {invalids.unique().to_list()}" if n else ""
            self._add(f"accepted:{column}", status, detail)
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    def check_range(self, column: str, min_val: float, max_val: float, warn_only: bool = False) -> None:
        try:
            if column not in self.df.columns:
                self._add(f"range:{column}", "FAIL", f"Coluna '{column}' nao encontrada")
                return
            out = self.df.filter(
                (pl.col(column) < min_val) | (pl.col(column) > max_val)
            )
            n = len(out)
            status = "OK" if n == 0 else ("WARN" if warn_only else "FAIL")
            self._add(f"range:{column}", status, f"{n} valores fora de [{min_val}, {max_val}]")
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    # ── Relatório ─────────────────────────────────────────────────────────────

    def report(self) -> str:
        try:
            lines = [f"\n{'='*55}", f"  Data Quality — {self.table_name}", f"{'='*55}"]
            for r in self.results:
                icon = {"OK": "[OK]  ", "WARN": "[WARN]", "FAIL": "[FAIL]"}.get(r.status, "[?]   ")
                detail = f" → {r.detail}" if r.detail else ""
                lines.append(f"  {icon} {r.check}{detail}")
            fails = sum(1 for r in self.results if r.status == "FAIL")
            warns = sum(1 for r in self.results if r.status == "WARN")
            lines.append(f"{'='*55}")
            lines.append(f"  Resultado: {fails} FAIL | {warns} WARN | {len(self.results)-fails-warns} OK")
            result = "\n".join(lines)
            if fails > 0:
                raise ValueError(
                    f"[DataQuality] {fails} check(s) FAIL em '{self.table_name}'. Veja o relatorio acima."
                )
            return result
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    def _add(self, check: str, status: str, detail: str = "") -> None:
        self.results.append(CheckResult(check=check, status=status, detail=detail))