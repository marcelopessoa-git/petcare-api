-- ---------------------------------------------------------------------
-- Trabalho 3 Desenvolvimento para Ciências de dados
-- Alunos: Mateus Pinheiro e Marcelo Hieda
-- ---------------------------------------------------------------------

SET NAMES utf8mb4;

DROP DATABASE IF EXISTS petcare;

CREATE DATABASE petcare
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE petcare;

-- ---------------------------------------------------------------------
-- Criação das Tabelas
-- ---------------------------------------------------------------------

CREATE TABLE tutores (
    id        INT          NOT NULL AUTO_INCREMENT,
    nome      VARCHAR(100) NOT NULL,
    telefone  VARCHAR(20)  NOT NULL,
    email     VARCHAR(120) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE uq_tutores_email (email)
) ENGINE=InnoDB;

CREATE TABLE pets (
    id               INT          NOT NULL AUTO_INCREMENT,
    nome             VARCHAR(60)  NOT NULL,
    especie          VARCHAR(20)  NOT NULL,
    raca             VARCHAR(60)  NULL,
    data_nascimento  DATE         NOT NULL,
    peso_kg          DECIMAL(5,2) NOT NULL,
    tutor_id         INT          NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT ck_pets_especie CHECK (especie IN ('cachorro', 'gato', 'ave', 'roedor', 'outro')),
    CONSTRAINT ck_pets_peso    CHECK (peso_kg > 0 AND peso_kg <= 200),
    CONSTRAINT fk_pets_tutor
        FOREIGN KEY (tutor_id) REFERENCES tutores (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE usuarios (
    id          INT          NOT NULL AUTO_INCREMENT,
    nome        VARCHAR(100) NOT NULL,
    email       VARCHAR(120) NOT NULL,
    senha_hash  VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE uq_usuarios_email (email)
) ENGINE=InnoDB;

CREATE TABLE tokens (
    id          INT          NOT NULL AUTO_INCREMENT,
    usuario_id  INT          NOT NULL,
    token       VARCHAR(64)  NOT NULL,
    expira_em   DATETIME     NOT NULL,
    PRIMARY KEY (id),
    UNIQUE uq_tokens_token (token),
    CONSTRAINT fk_tokens_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Inserts
-- ---------------------------------------------------------------------

INSERT INTO tutores (id, nome, telefone, email) VALUES
    (1, 'Ana Carolina Silva', '(61) 99123-4567', 'ana.silva@email.com'),
    (2, 'Bruno Oliveira',     '(61) 98234-5678', 'bruno.oliveira@email.com'),
    (3, 'Francisco Carlos Molina',       '(61) 99345-6789', 'francisco.molina@email.com'),
    (4, 'Diego Santos',       '(61) 98456-7890', 'diego.santos@email.com'),
    (5, 'Marcelo Pessoa',      '(61) 99567-8901', 'marcelo.pessoa@email.com'),
    (6, 'Fernanda Lima',      '(61) 98678-9012', 'fernanda.lima@email.com');

INSERT INTO pets (id, nome, especie, raca, data_nascimento, peso_kg, tutor_id) VALUES
    ( 1, 'Thor',      'cachorro', 'Golden Retriever', '2021-05-10', 32.50, 1),
    ( 2, 'Mia',       'gato',     'Siamês',           '2022-08-15',  4.20, 1),
    ( 3, 'Rex',       'cachorro', 'Pastor Alemão',    '2020-02-20', 35.00, 2),
    ( 4, 'Loro',      'ave',      'Calopsita',        '2023-01-12',  0.09, 2),
    ( 5, 'Luna',      'gato',     NULL,               '2023-11-03',  3.80, 3),
    ( 6, 'Bolinha',   'roedor',   'Hamster Sírio',    '2025-04-18',  0.15, 3),
    ( 7, 'Bob',       'cachorro', 'Poodle',           '2019-07-25',  8.40, 4),
    ( 8, 'Mel',       'cachorro', 'Vira-lata (SRD)',  '2022-03-30', 14.20, 4),
    ( 9, 'Nina',      'gato',     'Persa',            '2021-09-14',  4.60, 5),
    (10, 'Magnus',   'outro',    'Tucunaré',   '2018-12-01',  4.00, 5);

INSERT INTO usuarios (id, nome, email, senha_hash) VALUES
    (1, 'Administrador PetCare', 'admin@petcare.com.br', '$2b$12$DgjhGq0dP1HAEuNioXNTc.IN9/AwLYVDFi5JDYds7VmZeQrgfcxsm');