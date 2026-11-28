from datetime import date, datetime, timedelta
import secrets
from typing import Literal

import bcrypt
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr, Field, field_validator
import pymysql


app = FastAPI(
    title="API PetCare",
    description="API REST da clínica veterinária PetCare.",
    version="1.0.0",
)


def conectar():

    return pymysql.connect(
        host="localhost",
        port=3306,
        user="root",
        password="ceub123456",
        database="petcare",
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


class DadosLogin(BaseModel):
    email: EmailStr
    senha: str


class NovoTutor(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    telefone: str = Field(min_length=1, max_length=20)
    email: EmailStr = Field(max_length=120)


class NovoPet(BaseModel):
    nome: str = Field(min_length=2, max_length=60)
    especie: Literal["cachorro", "gato", "ave", "roedor", "outro"]
    raca: str | None = Field(default=None, max_length=60)
    data_nascimento: date
    peso_kg: float = Field(gt=0, le=200)
    tutor_id: int

    @field_validator("data_nascimento")
    @classmethod
    def validar_data_nascimento(cls, valor: date):
        if valor > date.today():
            raise ValueError("A data de nascimento não pode ser futura")
        return valor


# =====================================================================
# AUTENTICAÇÃO E SEGURANÇA
# =====================================================================

bearer = HTTPBearer(auto_error=False)


def exigir_token(credenciais: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credenciais is None:
        raise HTTPException(
            status_code=401,
            detail="Token não informado",
        )

    token = credenciais.credentials
    sql = """
        SELECT id
        FROM tokens
        WHERE token = %s
          AND expira_em > NOW()
    """

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, (token,))
            registro = cursor.fetchone()

    if not registro:
        raise HTTPException(
            status_code=401,
            detail="Token inválido ou expirado",
        )

    return token


@app.post("/login")
def login(dados: DadosLogin):
    sql_busca = """
        SELECT id, senha_hash
        FROM usuarios
        WHERE email = %s
    """

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql_busca, (dados.email,))
            usuario = cursor.fetchone()

            if not usuario or not bcrypt.checkpw(
                dados.senha.encode(), usuario["senha_hash"].encode()
            ):
                raise HTTPException(
                    status_code=401,
                    detail="Credenciais inválidas",
                )

            token = secrets.token_hex(32)
            expira_em = datetime.now() + timedelta(hours=2)

            sql_token = """
                INSERT INTO tokens (usuario_id, token, expira_em)
                VALUES (%s, %s, %s)
            """
            valores_token = (usuario["id"], token, expira_em)
            cursor.execute(sql_token, valores_token)

        conexao.commit()

    return {
        "token": token,
        "tipo": "Bearer",
        "expira_em": expira_em.isoformat(),
    }


@app.post("/logout", status_code=204)
def logout(token: str = Depends(exigir_token)):
    sql = "DELETE FROM tokens WHERE token = %s"

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, (token,))
        conexao.commit()

    return Response(status_code=204)


# =====================================================================
# ROTAS DE TUTORES
# =====================================================================

@app.get("/tutores")
def listar_tutores():
    sql = """
        SELECT id, nome, telefone, email
        FROM tutores
        ORDER BY id
    """

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql)
            tutores = cursor.fetchall()

    return {
        "total": len(tutores),
        "tutores": tutores,
    }


@app.get("/tutores/{tutor_id}")
def buscar_tutor(tutor_id: int):
    sql = """
        SELECT id, nome, telefone, email
        FROM tutores
        WHERE id = %s
    """

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, (tutor_id,))
            tutor = cursor.fetchone()

    if not tutor:
        raise HTTPException(
            status_code=404,
            detail="Tutor não encontrado",
        )

    return tutor


@app.get("/tutores/{tutor_id}/pets")
def listar_pets_do_tutor(tutor_id: int):
    sql_tutor = "SELECT id FROM tutores WHERE id = %s"
    sql_pets = """
        SELECT id, nome, especie, raca, data_nascimento, peso_kg, tutor_id
        FROM pets
        WHERE tutor_id = %s
        ORDER BY id
    """

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql_tutor, (tutor_id,))
            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Tutor não encontrado",
                )

            cursor.execute(sql_pets, (tutor_id,))
            pets = cursor.fetchall()

    return pets


@app.post("/tutores", status_code=201)
def cadastrar_tutor(novo_tutor: NovoTutor, token: str = Depends(exigir_token)):
    sql = """
        INSERT INTO tutores (nome, telefone, email)
        VALUES (%s, %s, %s)
    """
    valores = (
        novo_tutor.nome,
        novo_tutor.telefone,
        novo_tutor.email,
    )

    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute(sql, valores)
                novo_id = cursor.lastrowid
            conexao.commit()
    except pymysql.err.IntegrityError as erro:
        codigo = erro.args[0]
        if codigo == 1062:
            raise HTTPException(
                status_code=409,
                detail="Já existe um tutor com este e-mail",
            )
        raise

    return {
        "mensagem": "Tutor cadastrado com sucesso",
        "id": novo_id,
    }


@app.put("/tutores/{tutor_id}")
def atualizar_tutor(tutor_id: int, tutor: NovoTutor, token: str = Depends(exigir_token)):
    sql_verifica = "SELECT id FROM tutores WHERE id = %s"
    sql_update = """
        UPDATE tutores
        SET nome = %s,
            telefone = %s,
            email = %s
        WHERE id = %s
    """
    valores = (
        tutor.nome,
        tutor.telefone,
        tutor.email,
        tutor_id,
    )

    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute(sql_verifica, (tutor_id,))
                if not cursor.fetchone():
                    raise HTTPException(
                        status_code=404,
                        detail="Tutor não encontrado",
                    )

                cursor.execute(sql_update, valores)
            conexao.commit()
    except pymysql.err.IntegrityError as erro:
        codigo = erro.args[0]
        if codigo == 1062:
            raise HTTPException(
                status_code=409,
                detail="Já existe um tutor com este e-mail",
            )
        raise

    return {
        "id": tutor_id,
        "nome": tutor.nome,
        "telefone": tutor.telefone,
        "email": tutor.email,
    }


@app.delete("/tutores/{tutor_id}", status_code=204)
def deletar_tutor(tutor_id: int, token: str = Depends(exigir_token)):
    sql = "DELETE FROM tutores WHERE id = %s"

    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute(sql, (tutor_id,))

                if cursor.rowcount == 0:
                    raise HTTPException(
                        status_code=404,
                        detail="Tutor não encontrado",
                    )

            conexao.commit()
    except pymysql.err.IntegrityError as erro:
        codigo = erro.args[0]
        if codigo == 1451:
            raise HTTPException(
                status_code=409,
                detail="Não é possível excluir: existem pets vinculados a este tutor",
            )
        raise

    return Response(status_code=204)


# =====================================================================
# ROTAS DE PETS
# =====================================================================

@app.get("/pets")
def listar_pets(especie: Literal["cachorro", "gato", "ave", "roedor", "outro"] | None = None):
    with conectar() as conexao:
        with conexao.cursor() as cursor:
            if especie:
                sql = """
                    SELECT id, nome, especie, raca, data_nascimento, peso_kg, tutor_id
                    FROM pets
                    WHERE especie = %s
                    ORDER BY id
                """
                cursor.execute(sql, (especie,))
            else:
                sql = """
                    SELECT id, nome, especie, raca, data_nascimento, peso_kg, tutor_id
                    FROM pets
                    ORDER BY id
                """
                cursor.execute(sql)

            pets = cursor.fetchall()

    return pets


@app.get("/pets/{pet_id}")
def buscar_pet(pet_id: int):
    sql = """
        SELECT p.id, p.nome, p.especie, p.raca, p.data_nascimento, p.peso_kg,
               p.tutor_id, t.nome AS tutor
        FROM pets p
        JOIN tutores t ON t.id = p.tutor_id
        WHERE p.id = %s
    """

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, (pet_id,))
            pet = cursor.fetchone()

    if not pet:
        raise HTTPException(
            status_code=404,
            detail="Pet não encontrado",
        )

    return pet


@app.post("/pets", status_code=201)
def cadastrar_pet(novo_pet: NovoPet, token: str = Depends(exigir_token)):
    sql = """
        INSERT INTO pets (nome, especie, raca, data_nascimento, peso_kg, tutor_id)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    valores = (
        novo_pet.nome,
        novo_pet.especie,
        novo_pet.raca,
        novo_pet.data_nascimento,
        novo_pet.peso_kg,
        novo_pet.tutor_id,
    )

    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute(sql, valores)
                novo_id = cursor.lastrowid
            conexao.commit()
    except pymysql.err.IntegrityError as erro:
        codigo = erro.args[0]
        if codigo == 1452:
            raise HTTPException(
                status_code=422,
                detail="Tutor não encontrado",
            )
        raise

    return {
        "mensagem": "Pet cadastrado com sucesso",
        "id": novo_id,
    }


@app.put("/pets/{pet_id}")
def atualizar_pet(pet_id: int, pet: NovoPet, token: str = Depends(exigir_token)):
    sql_verifica = "SELECT id FROM pets WHERE id = %s"
    sql_update = """
        UPDATE pets
        SET nome = %s,
            especie = %s,
            raca = %s,
            data_nascimento = %s,
            peso_kg = %s,
            tutor_id = %s
        WHERE id = %s
    """
    valores = (
        pet.nome,
        pet.especie,
        pet.raca,
        pet.data_nascimento,
        pet.peso_kg,
        pet.tutor_id,
        pet_id,
    )

    try:
        with conectar() as conexao:
            with conexao.cursor() as cursor:
                cursor.execute(sql_verifica, (pet_id,))
                if not cursor.fetchone():
                    raise HTTPException(
                        status_code=404,
                        detail="Pet não encontrado",
                    )

                cursor.execute(sql_update, valores)
            conexao.commit()
    except pymysql.err.IntegrityError as erro:
        codigo = erro.args[0]
        if codigo == 1452:
            raise HTTPException(
                status_code=422,
                detail="Tutor não encontrado",
            )
        raise

    return {
        "id": pet_id,
        "nome": pet.nome,
        "especie": pet.especie,
        "raca": pet.raca,
        "data_nascimento": pet.data_nascimento,
        "peso_kg": pet.peso_kg,
        "tutor_id": pet.tutor_id,
    }


@app.delete("/pets/{pet_id}", status_code=204)
def deletar_pet(pet_id: int, token: str = Depends(exigir_token)):
    sql = "DELETE FROM pets WHERE id = %s"

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, (pet_id,))

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Pet não encontrado",
                )

        conexao.commit()

    return Response(status_code=204)