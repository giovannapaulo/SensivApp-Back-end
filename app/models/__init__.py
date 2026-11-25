
from sqlalchemy import (
    Column, BigInteger, Integer, String, Text, Boolean,
    Date, DateTime, ForeignKey
)
from app.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id_usuario = Column(BigInteger, primary_key=True, autoincrement=True)
    nome = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    senha_hash = Column(String, nullable=False)
    tipo_usuario = Column(String, nullable=False, default="paciente")
    url_foto = Column(Text, nullable=True)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime(timezone=True))
    atualizado_em = Column(DateTime(timezone=True))


class Paciente(Base):
    __tablename__ = "pacientes"

    id_paciente = Column(
        BigInteger, ForeignKey("usuarios.id_usuario"), primary_key=True
    )
    preferencia_tema = Column(String, default="claro")
    data_nascimento = Column(Date)
    criado_em = Column(DateTime(timezone=True))


class Profissional(Base):
    __tablename__ = "profissionais"

    id_profissional = Column(
        BigInteger, ForeignKey("usuarios.id_usuario"), primary_key=True
    )
    registro_profissional = Column(String, nullable=False, unique=True)
    especialidade = Column(String, nullable=False)
    descricao = Column(Text)
    criado_em = Column(DateTime(timezone=True))


class Acompanhamento(Base):
    __tablename__ = "acompanhamentos"

    id_vinculo = Column(BigInteger, primary_key=True, autoincrement=True)
    id_paciente = Column(
        BigInteger, ForeignKey("pacientes.id_paciente"), nullable=False
    )
    id_profissional = Column(
        BigInteger, ForeignKey("profissionais.id_profissional"), nullable=False
    )
    data_inicio = Column(Date)
    status = Column(String, default="ativo")
    criado_em = Column(DateTime(timezone=True))


class RegistroSintoma(Base):
    __tablename__ = "registros_sintomas"

    id_registro = Column(BigInteger, primary_key=True, autoincrement=True)
    id_paciente = Column(
        BigInteger, ForeignKey("pacientes.id_paciente"), nullable=False
    )
    data_hora = Column(DateTime(timezone=True))
    nivel_sobrecarga = Column(Integer, nullable=False)
    gravidade = Column(String)
    anotacoes_diario = Column(Text)
    origem_registro = Column(String, default="manual")
    criado_em = Column(DateTime(timezone=True))


class Tag(Base):
    __tablename__ = "tags"

    id_tag = Column(BigInteger, primary_key=True, autoincrement=True)
    nome = Column(String, nullable=False)
    descricao = Column(Text)


class PacienteSensibilidade(Base):
    __tablename__ = "paciente_sensibilidades"

    id_paciente = Column(
        BigInteger, ForeignKey("pacientes.id_paciente"), primary_key=True
    )
    id_tag = Column(
        BigInteger, ForeignKey("tags.id_tag"), primary_key=True
    )


class RegistroSintomaTag(Base):
    __tablename__ = "registro_sintoma_tags"

    id_registro = Column(
        BigInteger,
        ForeignKey("registros_sintomas.id_registro"),
        primary_key=True
    )
    id_tag = Column(
        BigInteger, ForeignKey("tags.id_tag"), primary_key=True
    )


class Artigo(Base):
    __tablename__ = "artigos"

    id_artigo = Column(BigInteger, primary_key=True, autoincrement=True)
    titulo = Column(String, nullable=False)
    resumo = Column(Text)
    conteudo = Column(Text, nullable=False)
    categoria = Column(String)
    imagem_url = Column(Text)
    autor = Column(String)
    publicado = Column(Boolean, default=True)
    data_publicacao = Column(DateTime(timezone=True))
    criado_em = Column(DateTime(timezone=True))


class DicaInformativa(Base):
    __tablename__ = "dicas_informativas"

    id_dica = Column(BigInteger, primary_key=True, autoincrement=True)
    titulo = Column(String, nullable=False)
    descricao = Column(Text, nullable=False)
    categoria = Column(String)
    icone = Column(String)
    cor = Column(String)
    ordem = Column(Integer, default=0)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime(timezone=True))


class SomRelaxante(Base):
    __tablename__ = "sons_relaxantes"

    id_som = Column(BigInteger, primary_key=True, autoincrement=True)
    titulo = Column(String, nullable=False)
    descricao = Column(Text)
    categoria = Column(String)
    imagem_url = Column(Text)
    audio_url = Column(Text, nullable=False)
    duracao_segundos = Column(Integer)
    publicado = Column(Boolean, default=True)
    criado_em = Column(DateTime(timezone=True))


class Meditacao(Base):
    __tablename__ = "meditacoes"

    id_meditacao = Column(BigInteger, primary_key=True, autoincrement=True)
    titulo = Column(String, nullable=False)
    descricao = Column(Text)
    categoria = Column(String)
    imagem_url = Column(Text)
    audio_url = Column(Text, nullable=False)
    duracao_segundos = Column(Integer)
    publicado = Column(Boolean, default=True)
    criado_em = Column(DateTime(timezone=True))


class ContatoEmergencia(Base):
    __tablename__ = "contatos_emergencia"

    id_contato = Column(BigInteger, primary_key=True, autoincrement=True)
    id_paciente = Column(
        BigInteger, ForeignKey("pacientes.id_paciente"), nullable=False
    )
    nome = Column(String, nullable=False)
    telefone = Column(String, nullable=False)
    parentesco = Column(String)
    principal = Column(Boolean, default=False)
    criado_em = Column(DateTime(timezone=True))


class Lembrete(Base):
    __tablename__ = "lembretes"

    id_lembrete = Column(BigInteger, primary_key=True, autoincrement=True)
    id_paciente = Column(
        BigInteger, ForeignKey("pacientes.id_paciente"), nullable=False
    )
    id_profissional = Column(
        BigInteger, ForeignKey("profissionais.id_profissional")
    )
    titulo = Column(String, nullable=False)
    descricao = Column(Text)
    data_hora = Column(DateTime(timezone=True), nullable=False)
    concluido = Column(Boolean, default=False)
    pausado = Column(Boolean, default=False)
    lido = Column(Boolean, default=False)
    criado_em = Column(DateTime(timezone=True))


class SessaoDiarioProfissional(Base):
    __tablename__ = "sessoes_diario_profissional"

    id_sessao = Column(BigInteger, primary_key=True, autoincrement=True)
    id_vinculo = Column(
        BigInteger, ForeignKey("acompanhamentos.id_vinculo"), nullable=False
    )
    data_sessao = Column(DateTime(timezone=True), nullable=False)
    anotacoes_profissional = Column(Text)
    licao_de_casa = Column(Text)
    criado_em = Column(DateTime(timezone=True))


class FavoritoArtigo(Base):
    __tablename__ = "favoritos_artigos"

    id_paciente = Column(
        BigInteger, ForeignKey("pacientes.id_paciente"), primary_key=True
    )
    id_artigo = Column(
        BigInteger, ForeignKey("artigos.id_artigo"), primary_key=True
    )
    data_favorito = Column(DateTime(timezone=True))


class FavoritoSom(Base):
    __tablename__ = "favoritos_sons"

    id_paciente = Column(
        BigInteger, ForeignKey("pacientes.id_paciente"), primary_key=True
    )
    id_som = Column(
        BigInteger, ForeignKey("sons_relaxantes.id_som"), primary_key=True
    )
    data_favorito = Column(DateTime(timezone=True))


class FavoritoMeditacao(Base):
    __tablename__ = "favoritos_meditacoes"

    id_paciente = Column(
        BigInteger, ForeignKey("pacientes.id_paciente"), primary_key=True
    )
    id_meditacao = Column(
        BigInteger, ForeignKey("meditacoes.id_meditacao"), primary_key=True
    )
    data_favorito = Column(DateTime(timezone=True))
