# Armazém de Dados para Operações Clínicas

## Índice
- [Sobre o Projeto](#sobre-o-projeto)
- [Como Clonar ou Baixar](#como-clonar-ou-baixar)
- [Como Executar](#como-executar)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Licença](#licença)

## Sobre o Projeto
### Título
Armazém de Dados para Operações Clínicas

### Descrição
O objetivo deste projeto é estruturar um Armazém de Dados (Data Warehouse) utilizando dados clínicos anonimizados e transformar registros normalizados de transações (modelo OLTP - Online Transaction Processing) de atendimentos hospitalares guardados no Data Warehouse em um Data Mart modelado em Esquema Estrela (modelo OLAP - Online Analytical Processing), permitindo gerar relatórios e responder a perguntas críticas sobre sobre as transações sem ter que consultar todos os dados presentes no Data Warehouse, garantindo baixo tempo de resposta e integridade referencial.

Para simular o ciclo de vida real de dados sensíveis e clínicos dentro de uma organização de saúde (além de respeitar a Lei Geral de Proteção de Dados - LGPD - Lei 13.709/2018), os dados todos passam por uma fase de anonimização. 

### Tecnologias Adotadas
- SQL
- PostgreSQL
- Docker
- Docker-Compose
- Python 

## Como Clonar ou Baixar

### Clonar via HTTPS
```bash
git clone https://github.com/PedronSol/clinical-data-warehouse.git
```

Ao clonar por este método, uma cópia local deste repositório será adicionada à sua máquina.

### Baixar como Arquivo ".zip"

1. Acesse a página do repositório no GitHub
2. Clique no botão **Code** (verde)
3. Selecione **Download ZIP**
4. Extraia o arquivo ".zip" para o local desejado em seu computador

## Como Executar

## Estrutura do Projeto

### Modelo Lógico do Banco de Dados
<img width="1256" height="1170" alt="Clinical Data Warehouse" src="https://github.com/user-attachments/assets/644a0ff5-c9e0-4291-bcea-d51fc8f64f60" />


