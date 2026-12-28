from __future__ import annotations

import argparse
import csv
import hashlib
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from faker import Faker

ESPECIALIDADES = [
    ("2251-25", "Clínica Médica", True),
    ("2251-20", "Cardiologia", True),
    ("2252-50", "Ortopedia e Traumatologia", True),
    ("2251-70", "Pediatria", True),
    ("2251-55", "Endocrinologia", True),
    ("2251-42", "Geriatria", True),
    ("2252-25", "Cirurgia Geral", True),
    ("2251-65", "Gastroenterologia", False),
]

UNIDADES = [
    ("PS Central", "Pronto_Socorro", "Emergência", 1),
    ("Triagem e Observação", "Pronto_Socorro", "Observação", 1),
    ("Enfermaria Clínica A", "Internacao", "Ala Norte", 2),
    ("Enfermaria Cirúrgica B", "Internacao", "Ala Sul", 3),
    ("UTI Adulto", "UTI", "UTI Geral", 4),
    ("Ambulatório Geral", "Ambulatorio", "Consultórios", 1),
]

CONVENIOS = [
    ("000000", "SUS", "SUS", True),
    ("326305", "Unimed", "Plano_Saude", True),
    ("417239", "Bradesco Saúde", "Plano_Saude", True),
    ("359017", "SulAmérica", "Plano_Saude", True),
    ("999991", "Particular", "Particular", True),
    ("312456", "Amil", "Plano_Saude", False),
]

DIAGNOSTICOS = [
    ("J06.9", "Infecção aguda das vias aéreas superiores", "Doenças do aparelho respiratório", False),
    ("I10", "Hipertensão essencial (primária)", "Doenças do aparelho circulatório", True),
    ("E11.9", "Diabetes mellitus tipo 2 sem complicações", "Doenças endócrinas e metabólicas", True),
    ("K29.7", "Gastrite não especificada", "Doenças do aparelho digestivo", False),
    ("S52.5", "Fratura da extremidade distal do rádio", "Lesões e envenenamentos", False),
    ("R10.4", "Outras dores abdominais e as não especificadas", "Sintomas e sinais anormais", False),
    ("J18.9", "Pneumonia não especificada", "Doenças do aparelho respiratório", False),
    ("N39.0", "Infecção do trato urinário de localização não especificada", "Doenças do aparelho geniturinário", False),
    ("I21.9", "Infarto agudo do miocárdio não especificado", "Doenças do aparelho circulatório", True),
    ("G43.9", "Enxaqueca não especificada", "Doenças do sistema nervoso", True),
]

TIPOS_LEITO = ["Enfermaria", "UTI_Adulto", "Observacao", "Isolamento"]
STATUS_LEITO = ["Livre", "Ocupado", "Higienizacao", "Manutencao"]
SEXOS = ["M", "F", "Outro", "Nao_Informado"]
TIPOS_ATENDIMENTO = ["Emergencia", "Urgencia", "Eletivo", "Retorno"]
RISCOS = ["Vermelho", "Laranja", "Amarelo", "Verde", "Azul"]
STATUS_FAT = ["Pendente", "Auditado", "Faturado", "Glosado"]


def sha256_cpf(cpf: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{cpf}".encode("utf-8")).hexdigest()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def pick_turno_hour(rng: random.Random) -> int:
    # Picos realistas: manhã (8-11h) e início da noite (18-21h)
    weights = [
        1, 1, 1, 1, 1, 1, 2, 4, 7, 8, 7, 6,
        5, 5, 4, 4, 5, 6, 8, 9, 7, 5, 3, 2,
    ]
    return rng.choices(range(24), weights=weights, k=1)[0]


def generate_all(
    out_dir: Path,
    n_pacientes: int = 3500,
    n_medicos: int = 80,
    n_leitos: int = 120,
    n_atendimentos: int = 10000,
    seed: int = 42,
    salt: str = "medflow-synth-salt",
) -> None:
    rng = random.Random(seed)
    fake = Faker("pt_BR")
    fake.seed_instance(seed)

    now = datetime.now(timezone.utc)
    start_window = now - timedelta(days=365)

    # 1. especialidades
    especialidades_rows = [
        {
            "especialidade_id": i + 1,
            "codigo_cbo": cbo,
            "nome": nome,
            "is_ativa": ativa,
        }
        for i, (cbo, nome, ativa) in enumerate(ESPECIALIDADES)
    ]
    ativas_esp_ids = [r["especialidade_id"] for r in especialidades_rows if r["is_ativa"]]

    # 2. unidades_hospitalares
    unidades_rows = [
        {
            "unidade_id": i + 1,
            "nome": nome,
            "tipo_unidade": tipo,
            "ala": ala,
            "andar": andar,
        }
        for i, (nome, tipo, ala, andar) in enumerate(UNIDADES)
    ]
    unidade_ids = [r["unidade_id"] for r in unidades_rows]

    # 3. convenios
    convenios_rows = [
        {
            "convenio_id": i + 1,
            "codigo_ans": ans,
            "nome": nome,
            "modalidade": mod,
            "is_ativo": ativa,
        }
        for i, (ans, nome, mod, ativa) in enumerate(CONVENIOS)
    ]
    convenio_ids = [r["convenio_id"] for r in convenios_rows]

    # 4. diagnosticos_cid
    diag_rows = [
        {
            "cid_id": i + 1,
            "codigo_cid10": cod,
            "descricao": desc,
            "capitulo": cap,
            "grupo_cronico": cron,
        }
        for i, (cod, desc, cap, cron) in enumerate(DIAGNOSTICOS)
    ]
    diag_ids = [r["cid_id"] for r in diag_rows]

    # 5. medicos
    medicos_rows = []
    used_crms: set[str] = set()
    for i in range(n_medicos):
        while True:
            crm = f"CRM-{rng.randint(1000, 99999)}/RN"
            if crm not in used_crms:
                used_crms.add(crm)
                break
        esp_id = rng.choice(ativas_esp_ids if rng.random() < 0.95 else [r["especialidade_id"] for r in especialidades_rows])
        admissao = fake.date_between(start_date="-15y", end_date="-30d")
        medicos_rows.append(
            {
                "medico_id": i + 1,
                "especialidade_id": esp_id,
                "crm": crm,
                "nome_completo": f"Dr(a). {fake.name()}",
                "is_ativo": rng.random() < 0.92,
                "data_admissao": admissao.isoformat(),
            }
        )
    medico_ids = [r["medico_id"] for r in medicos_rows]

    # 6. leitos
    leitos_rows = []
    for i in range(n_leitos):
        uid = rng.choice(unidade_ids)
        tipo = rng.choice(TIPOS_LEITO)
        leitos_rows.append(
            {
                "leito_id": i + 1,
                "unidade_id": uid,
                "codigo_leito": f"L-{uid:02d}-{i + 1:03d}",
                "tipo_leito": tipo,
                "status_atual": rng.choice(STATUS_LEITO),
                "is_ativo": rng.random() < 0.96,
            }
        )
    leito_ids = [r["leito_id"] for r in leitos_rows]

    # 7. pacientes
    pacientes_rows = []
    used_hashes: set[str] = set()
    for i in range(n_pacientes):
        while True:
            cpf_raw = fake.cpf()
            h = sha256_cpf(cpf_raw, salt)
            if h not in used_hashes:
                used_hashes.add(h)
                break
        nasc = fake.date_of_birth(minimum_age=0, maximum_age=98)
        criado = start_window + timedelta(seconds=rng.randint(0, 365 * 86400))
        sexo = rng.choices(SEXOS, weights=[46, 49, 2, 3], k=1)[0]
        pacientes_rows.append(
            {
                "paciente_id": i + 1,
                "nome_completo": fake.name(),
                "cpf_hash": h,
                "data_nascimento": nasc.isoformat(),
                "sexo": sexo,
                "cidade": fake.city() if rng.random() < 0.95 else "",
                "uf": fake.estado_sigla() if rng.random() < 0.95 else "",
                "criado_em": criado.isoformat(),
            }
        )
    paciente_ids = [r["paciente_id"] for r in pacientes_rows]

    # 8. atendimentos (com ~6% de readmissões em até 72h)
    atendimentos_rows = []
    recent_discharges: list[tuple[int, int, datetime]] = []

    for i in range(n_atendimentos):
        at_id = i + 1
        is_readmission = bool(recent_discharges) and rng.random() < 0.06

        if is_readmission:
            pac_id, conv_id, prev_alta = rng.choice(recent_discharges)
            entrada = prev_alta + timedelta(hours=rng.uniform(2, 71))
            if entrada > now:
                entrada = now - timedelta(hours=rng.uniform(1, 24))
            tipo_at = "Retorno"
        else:
            pac_id = rng.choice(paciente_ids)
            conv_id = rng.choices(convenio_ids, weights=[35, 25, 15, 10, 10, 5], k=1)[0]
            base_day = start_window + timedelta(days=rng.randint(0, 364))
            entrada = base_day.replace(
                hour=pick_turno_hour(rng),
                minute=rng.randint(0, 59),
                second=rng.randint(0, 59),
                microsecond=0,
            )
            tipo_at = rng.choices(TIPOS_ATENDIMENTO, weights=[30, 35, 25, 10], k=1)[0]

        risco = (
            rng.choices(RISCOS, weights=[5, 15, 30, 35, 15], k=1)[0]
            if tipo_at in ("Emergencia", "Urgencia", "Retorno")
            else ""
        )

        # Triagem (nula em ~5% dos casos)
        if rng.random() < 0.05:
            triagem = None
        else:
            triagem = entrada + timedelta(minutes=rng.randint(2, 35))

        # Evasão pré-consulta (~4%)
        evadiu_antes = triagem is not None and rng.random() < 0.04

        if evadiu_antes:
            inicio_at = None
            medico_id = ""
            cid_id = ""
            leito_id = ""
            is_internado = False
            desfecho = "Evasao"
            alta = triagem + timedelta(minutes=rng.randint(15, 120))
            valor_faturado = "0.00"
            status_fat = "Pendente"
        else:
            base_espera = triagem or entrada
            espera_min = {
                "Vermelho": rng.randint(0, 10),
                "Laranja": rng.randint(5, 25),
                "Amarelo": rng.randint(15, 70),
                "Verde": rng.randint(30, 180),
                "Azul": rng.randint(45, 240),
            }.get(risco, rng.randint(10, 90))
            inicio_at = base_espera + timedelta(minutes=espera_min)
            medico_id = str(rng.choice(medico_ids))

            # Diagnóstico pode estar pendente (~6%)
            cid_id = "" if rng.random() < 0.06 else str(rng.choice(diag_ids))

            is_internado = tipo_at == "Emergencia" and rng.random() < 0.32 or rng.random() < 0.08
            leito_id = str(rng.choice(leito_ids)) if (is_internado or rng.random() < 0.18) else ""

            # ~3% ainda em atendimento / sem alta
            if rng.random() < 0.03:
                alta = None
                desfecho = "Internado" if is_internado else "Em_Atendimento"
            else:
                permanencia_h = rng.uniform(48, 240) if is_internado else rng.uniform(0.5, 8)
                alta = inicio_at + timedelta(hours=permanencia_h)
                if alta > now:
                    alta = now - timedelta(minutes=rng.randint(5, 60))
                if is_internado:
                    desfecho = rng.choices(["Alta_Medica", "Transferido", "Obito"], weights=[82, 10, 8], k=1)[0]
                else:
                    desfecho = rng.choices(["Alta_Medica", "Evasao", "Transferido"], weights=[92, 5, 3], k=1)[0]
                if desfecho == "Alta_Medica":
                    recent_discharges.append((pac_id, conv_id, alta))
                    if len(recent_discharges) > 500:
                        recent_discharges.pop(0)

            base_valor = rng.uniform(180, 900) if not is_internado else rng.uniform(2500, 28000)
            if conv_id == 1:  # SUS (referência simbólica)
                base_valor *= 0.45
            valor_faturado = f"{base_valor:.2f}"
            status_fat = rng.choices(STATUS_FAT, weights=[20, 25, 48, 7], k=1)[0]

        unidade_id = rng.choice(unidade_ids)
        obs = "" if rng.random() < 0.35 else fake.sentence(nb_words=8)

        atendimentos_rows.append(
            {
                "atendimento_id": at_id,
                "paciente_id": pac_id,
                "unidade_id": unidade_id,
                "leito_id": leito_id,
                "convenio_id": conv_id,
                "medico_id": medico_id,
                "cid_id": cid_id,
                "numero_protocolo": f"ATD-{entrada.strftime('%Y%m%d')}-{at_id:06d}",
                "tipo_atendimento": tipo_at,
                "classificacao_risco": risco,
                "data_entrada": entrada.isoformat(),
                "data_triagem": triagem.isoformat() if triagem else "",
                "data_inicio_atendimento": inicio_at.isoformat() if inicio_at else "",
                "data_alta": alta.isoformat() if alta else "",
                "desfecho": desfecho,
                "is_internado": is_internado,
                "valor_faturado": valor_faturado,
                "status_faturamento": status_fat,
                "observacoes_clinicas": obs,
            }
        )

    write_csv(out_dir / "especialidades.csv", ["especialidade_id", "codigo_cbo", "nome", "is_ativa"], especialidades_rows)
    write_csv(out_dir / "unidades_hospitalares.csv", ["unidade_id", "nome", "tipo_unidade", "ala", "andar"], unidades_rows)
    write_csv(out_dir / "convenios.csv", ["convenio_id", "codigo_ans", "nome", "modalidade", "is_ativo"], convenios_rows)
    write_csv(out_dir / "diagnosticos_cid.csv", ["cid_id", "codigo_cid10", "descricao", "capitulo", "grupo_cronico"], diag_rows)
    write_csv(out_dir / "medicos.csv", ["medico_id", "especialidade_id", "crm", "nome_completo", "is_ativo", "data_admissao"], medicos_rows)
    write_csv(out_dir / "leitos.csv", ["leito_id", "unidade_id", "codigo_leito", "tipo_leito", "status_atual", "is_ativo"], leitos_rows)
    write_csv(out_dir / "pacientes.csv", ["paciente_id", "nome_completo", "cpf_hash", "data_nascimento", "sexo", "cidade", "uf", "criado_em"], pacientes_rows)
    write_csv(
        out_dir / "atendimentos.csv",
        [
            "atendimento_id", "paciente_id", "unidade_id", "leito_id", "convenio_id",
            "medico_id", "cid_id", "numero_protocolo", "tipo_atendimento", "classificacao_risco",
            "data_entrada", "data_triagem", "data_inicio_atendimento", "data_alta",
            "desfecho", "is_internado", "valor_faturado", "status_faturamento", "observacoes_clinicas",
        ],
        atendimentos_rows,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera CSVs sintéticos para o banco OLTP hospitalar.")
    parser.add_argument("--out-dir", type=Path, default=Path("data/seed"), help="Diretório de saída dos CSVs")
    parser.add_argument("--pacientes", type=int, default=3500)
    parser.add_argument("--medicos", type=int, default=80)
    parser.add_argument("--leitos", type=int, default=120)
    parser.add_argument("--atendimentos", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    generate_all(
        out_dir=args.out_dir,
        n_pacientes=args.pacientes,
        n_medicos=args.medicos,
        n_leitos=args.leitos,
        n_atendimentos=args.atendimentos,
        seed=args.seed,
    )
    print(f"CSVs gerados em: {args.out_dir.resolve()}")


if __name__ == "__main__":
    main()
