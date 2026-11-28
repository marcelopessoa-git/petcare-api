# PetCare API · FastAPI

API REST da clínica veterinária PetCare desenvolvida com FastAPI e MySQL.

## Integrantes

* Mateus Pinheiro
* Marcelo Hieda

## Como Rodar o Projeto

1. **Banco de dados:** Importe o arquivo `banco.sql` no MySQL para criar o banco `petcare` e os dados iniciais:
   ```bash
   mysql -u root -p --default-character-set=utf8mb4 -e "source banco.sql"
   ```

2. **Ambiente virtual e dependências:**
   ```bash
   python -m venv .venv
   # Ative o ambiente (.venv\Scripts\activate no Windows ou source .venv/bin/activate no Linux/macOS)
   pip install -r requirements.txt
   ```

3. **Executar a API:**
   ```bash
   fastapi dev main.py
   ```
   A API ficará acessível em `http://127.0.0.1:8000` (documentação em `/docs`).

## Usuário de Teste

* **E-mail:** `admin@petcare.com.br`
* **Senha:** `petcare123`

## Regra de Exclusão de Tutores

Foi utilizada a restrição **`ON DELETE RESTRICT`** na chave estrangeira `tutor_id` da tabela `pets`. Não é possível excluir um tutor que ainda tenha pets cadastrados (retorna `409 Conflict`). A exclusão (`204`) só é permitida para tutores sem pets vinculados.

## Comparação: PHP vs. Python (FastAPI)

Embora nosso grupo não tenha desenvolvido a versão anterior em PHP (Trabalho 1), a comparação entre as duas abordagens deixa clara a diferença de esforço. Enquanto uma API construída com roteador manual em PHP exige escrever na mão o tratamento de rotas, leitura de JSON e validações de entrada, o desenvolvimento em Python com FastAPI automatiza esses processos por meio de decoradores de rota, modelos Pydantic, injeção de dependência com `Depends` e documentação interativa gerada automaticamente em `/docs`, reduzindo significativamente o código repetitivo e o tempo de implementação.