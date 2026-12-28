CREATE TABLE pacientes (
  "paciente_id" serial PRIMARY KEY,
  "nome_completo" varchar(150) NOT NULL,
  "cpf_hash" char(64) UNIQUE NOT NULL,
  "data_nascimento" date NOT NULL,
  "sexo" varchar(20) CHECK (sexo in ('M', 'F', 'Outro', 'Nao_Informado')),
  "cidade" varchar(100),
  "uf" char(2),
  "criado_em" timestamp DEFAULT (now())
);

CREATE TABLE especialidades (
  "especialidade_id" serial PRIMARY KEY,
  "codigo_cbo" varchar(20) UNIQUE,
  "nome" varchar(100) UNIQUE NOT NULL,
  "is_ativa" bool NOT NULL DEFAULT true
);

CREATE TABLE medicos (
  "medico_id" serial PRIMARY KEY,
  "especialidade_id" int NOT NULL,
  "crm" varchar(20) UNIQUE NOT NULL,
  "nome_completo" varchar(150) NOT NULL,
  "is_ativo" bool NOT NULL DEFAULT true,
  "data_admissao" date
);

CREATE TABLE unidades_hospitalares (
  "unidade_id" serial PRIMARY KEY,
  "nome" varchar(150) NOT NULL,
  "tipo_unidade" varchar(50),
  "ala" varchar(60),
  "andar" smallint
);

CREATE TABLE leitos (
  "leito_id" serial PRIMARY KEY,
  "unidade_id" int NOT NULL,
  "codigo_leito" varchar(30) UNIQUE NOT NULL,
  "tipo_leito" varchar(40),
  "status_atual" varchar(30),
  "is_ativo" bool NOT NULL DEFAULT true
);

CREATE TABLE convenios (
  "convenio_id" serial PRIMARY KEY,
  "codigo_ans" varchar(20) UNIQUE,
  "nome" varchar(120) UNIQUE NOT NULL,
  "modalidade" varchar(40),
  "is_ativo" bool NOT NULL DEFAULT true
);

CREATE TABLE diagnosticos_cid (
  "cid_id" serial PRIMARY KEY,
  "codigo_cid10" varchar(10) UNIQUE NOT NULL,
  "descricao" text NOT NULL,
  "capitulo" varchar(120),
  "grupo_cronico" bool NOT NULL DEFAULT false
);

CREATE TABLE atendimentos (
  "atendimento_id" bigserial PRIMARY KEY,
  "paciente_id" int NOT NULL,
  "medico_id" int,
  "diagnostico_id" int,
  "unidade_hospitalar_id" int,
  "leito_alocado_id" int,
  "cid_id" int,
  "convenio_id" int NOT NULL,
  "numero_protocolo" varchar(40) UNIQUE NOT NULL,
  "tipo_atendimento" varchar(30) NOT NULL,
  "classificacao_risco" varchar(20) CHECK (classificacao_risco in ('Vermelho', 'Laranja', 'Amarelo', 'Verde', 'Azul')),
  "data_entrada" timestamp NOT NULL,
  "data_triagem" timestamp,
  "data_inicio_atendimento" timestamp,
  "data_alta" timestamp,
  "desfecho" varchar(40),
  "is_internado" bool NOT NULL DEFAULT false,
  "valor_faturado" numeric(12,2) CHECK (valor_faturado >= 0),
  "status_faturamento" varchar(30),
  "observacoes_clinicas" text
);

ALTER TABLE "medicos" ADD FOREIGN KEY ("especialidade_id") REFERENCES "especialidades" ("especialidade_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "atendimentos" ADD FOREIGN KEY ("paciente_id") REFERENCES "pacientes" ("paciente_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "atendimentos" ADD FOREIGN KEY ("medico_id") REFERENCES "medicos" ("medico_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "atendimentos" ADD FOREIGN KEY ("diagnostico_id") REFERENCES "diagnosticos_cid" ("cid_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "atendimentos" ADD FOREIGN KEY ("unidade_hospitalar_id") REFERENCES "unidades_hospitalares" ("unidade_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "atendimentos" ADD FOREIGN KEY ("leito_alocado_id") REFERENCES "leitos" ("leito_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "atendimentos" ADD FOREIGN KEY ("convenio_id") REFERENCES "convenios" ("convenio_id") DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "leitos" ADD FOREIGN KEY ("unidade_id") REFERENCES "unidades_hospitalares" ("unidade_id") DEFERRABLE INITIALLY IMMEDIATE;