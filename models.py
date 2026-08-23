"""
ConnecTEA - Modelos do banco de dados
Cobre RN01 ao RN20
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import hashlib
import json

db = SQLAlchemy()

# ─────────────────────────────────────────────
# Tabelas de associação (many-to-many)
# ─────────────────────────────────────────────

user_sensory_needs = db.Table(
    "user_sensory_needs",
    db.Column("user_id",        db.Integer, db.ForeignKey("users.id"),         nullable=False),
    db.Column("sensory_need_id", db.Integer, db.ForeignKey("sensory_needs.id"), nullable=False),
)

profile_sensory_features = db.Table(
    "profile_sensory_features",
    db.Column("profile_id",         db.Integer, db.ForeignKey("profiles.id"),          nullable=False),
    db.Column("sensory_feature_id", db.Integer, db.ForeignKey("sensory_features.id"),  nullable=False),
)

profile_specialties = db.Table(
    "profile_specialties",
    db.Column("profile_id",    db.Integer, db.ForeignKey("profiles.id"),    nullable=False),
    db.Column("specialty_id",  db.Integer, db.ForeignKey("specialties.id"), nullable=False),
)


# ─────────────────────────────────────────────
# RN01 — Usuários
# ─────────────────────────────────────────────

class User(UserMixin, db.Model):
    """Usuários da plataforma: pessoa com TEA, familiar/responsável, profissional ou estabelecimento."""

    __tablename__ = "users"

    id           = db.Column(db.Integer, primary_key=True)
    name         = db.Column(db.String(120), nullable=False)
    email        = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    # Tipo de conta
    # "tea" | "family" | "professional" | "establishment" | "community" | "admin"
    role         = db.Column(db.String(30), nullable=False, default="community")

    avatar_url   = db.Column(db.String(300))
    bio          = db.Column(db.Text)
    phone        = db.Column(db.String(30))
    city         = db.Column(db.String(100))
    state        = db.Column(db.String(50))
    is_active    = db.Column(db.Boolean, default=True)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # RN02 — Perfil sensorial
    sensory_profile  = db.relationship("SensoryProfile",  back_populates="user",  uselist=False, cascade="all, delete-orphan")
    sensory_needs    = db.relationship("SensoryNeed",      secondary=user_sensory_needs, backref="users")

    # Perfil público (profissional ou estabelecimento)
    profile          = db.relationship("Profile",          back_populates="user",  uselist=False, cascade="all, delete-orphan",
                                       primaryjoin="User.id==Profile.user_id", foreign_keys="Profile.user_id")

    # Avaliações feitas pelo usuário
    reviews          = db.relationship("Review",           back_populates="author", cascade="all, delete-orphan")

    # Agendamentos
    appointments     = db.relationship("Appointment",      back_populates="user",  cascade="all, delete-orphan")

    # Denúncias
    reports          = db.relationship("Report",           back_populates="reporter", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id":         self.id,
            "name":       self.name,
            "email":      self.email,
            "role":       self.role,
            "avatar_url": self.avatar_url,
            "bio":        self.bio,
            "city":       self.city,
            "state":      self.state,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# ─────────────────────────────────────────────
# RN02 — Perfil sensorial do usuário
# ─────────────────────────────────────────────

class SensoryNeed(db.Model):
    """Catálogo de necessidades/sensibilidades sensoriais."""

    __tablename__ = "sensory_needs"

    id          = db.Column(db.Integer, primary_key=True)
    # Categoria: "auditory" | "visual" | "tactile" | "olfactory" | "movement" | "communication"
    category    = db.Column(db.String(50), nullable=False)
    label       = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    icon        = db.Column(db.String(50))   # nome do ícone (ex: "ear", "eye")

    def to_dict(self):
        return {
            "id":          self.id,
            "category":    self.category,
            "label":       self.label,
            "description": self.description,
            "icon":        self.icon,
        }


class SensoryProfile(db.Model):
    """Perfil sensorial detalhado do usuário (RN02)."""

    __tablename__ = "sensory_profiles"

    id                   = db.Column(db.Integer, primary_key=True)
    user_id              = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    # Sensibilidades em escala 1–5 (1 = sem sensibilidade, 5 = alta sensibilidade)
    auditory_sensitivity = db.Column(db.Integer, default=3)   # auditiva
    visual_sensitivity   = db.Column(db.Integer, default=3)   # visual
    tactile_sensitivity  = db.Column(db.Integer, default=3)   # tátil
    olfactory_sensitivity = db.Column(db.Integer, default=3)  # olfativa
    movement_sensitivity = db.Column(db.Integer, default=3)   # movimento/vestibular

    # Preferências de comunicação
    communication_notes  = db.Column(db.Text)

    # Anotações gerais
    notes                = db.Column(db.Text)
    updated_at           = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship("User", back_populates="sensory_profile")

    def to_dict(self):
        return {
            "auditory_sensitivity":  self.auditory_sensitivity,
            "visual_sensitivity":    self.visual_sensitivity,
            "tactile_sensitivity":   self.tactile_sensitivity,
            "olfactory_sensitivity": self.olfactory_sensitivity,
            "movement_sensitivity":  self.movement_sensitivity,
            "communication_notes":   self.communication_notes,
            "notes":                 self.notes,
        }


# ─────────────────────────────────────────────
# RN05/RN13 — Perfis públicos (profissional ou estabelecimento)
# ─────────────────────────────────────────────

class Specialty(db.Model):
    """Especialidades / categorias de serviço."""

    __tablename__ = "specialties"

    id    = db.Column(db.Integer, primary_key=True)
    name  = db.Column(db.String(100), unique=True, nullable=False)
    icon  = db.Column(db.String(50))

    def to_dict(self):
        return {"id": self.id, "name": self.name, "icon": self.icon}


class SensoryFeature(db.Model):
    """Características sensoriais que um estabelecimento/profissional pode oferecer (RN04)."""

    __tablename__ = "sensory_features"

    id          = db.Column(db.Integer, primary_key=True)
    category    = db.Column(db.String(50), nullable=False)   # "noise" | "light" | "movement" | "routine" | "other"
    label       = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    icon        = db.Column(db.String(50))

    def to_dict(self):
        return {
            "id":          self.id,
            "category":    self.category,
            "label":       self.label,
            "description": self.description,
            "icon":        self.icon,
        }


class Profile(db.Model):
    """
    Perfil público de profissional ou estabelecimento.
    RN05 — Cadastro de profissionais e estabelecimentos
    RN06 — Verificação / selo TEA
    RN12 — Transparência das informações
    RN13 — Diferenciação entre profissionais e estabelecimentos
    RN04 — Informações sobre o ambiente
    """

    __tablename__ = "profiles"

    id              = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    # "professional" | "establishment"
    profile_type    = db.Column(db.String(30), nullable=False)

    display_name    = db.Column(db.String(150), nullable=False)
    description     = db.Column(db.Text)
    cover_url       = db.Column(db.String(300))
    logo_url        = db.Column(db.String(300))

    # Localização
    address         = db.Column(db.String(300))
    city            = db.Column(db.String(100))
    state           = db.Column(db.String(50))
    zip_code        = db.Column(db.String(15))
    latitude        = db.Column(db.Float)
    longitude       = db.Column(db.Float)

    # Contato
    website         = db.Column(db.String(200))
    phone           = db.Column(db.String(30))
    whatsapp        = db.Column(db.String(30))

    # RN04 — Características do ambiente
    noise_level     = db.Column(db.Integer, default=3)   # 1=silencioso … 5=muito barulhento
    light_level     = db.Column(db.Integer, default=3)   # 1=suave … 5=intenso
    movement_level  = db.Column(db.Integer, default=3)   # 1=calmo … 5=muito movimentado
    routine_notes   = db.Column(db.Text)                  # descrição da rotina
    sensory_notes   = db.Column(db.Text)                  # outros estímulos sensoriais

    # RN06 — Selo de verificação TEA
    tea_verified    = db.Column(db.Boolean, default=False)
    verification_doc = db.Column(db.String(300))          # caminho do documento enviado
    verified_at     = db.Column(db.DateTime)
    verified_by     = db.Column(db.Integer, db.ForeignKey("users.id"))

    # Agendamentos disponíveis (RN16)
    accepts_booking = db.Column(db.Boolean, default=False)

    # Controle
    is_active       = db.Column(db.Boolean, default=True)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at      = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_info_update = db.Column(db.DateTime, default=datetime.utcnow)  # RN18

    __table_args__ = (
        db.Index("ix_profiles_active_type", "is_active", "profile_type"),
        db.Index("ix_profiles_city",        "city"),
        db.Index("ix_profiles_verified",    "tea_verified"),
    )

    # Relacionamentos
    user             = db.relationship("User",            back_populates="profile", foreign_keys="Profile.user_id")
    specialties      = db.relationship("Specialty",       secondary=profile_specialties, backref="profiles")
    sensory_features = db.relationship("SensoryFeature",  secondary=profile_sensory_features, backref="profiles")
    reviews          = db.relationship("Review",          back_populates="profile", cascade="all, delete-orphan")
    appointments     = db.relationship("Appointment",     back_populates="profile", cascade="all, delete-orphan")
    reports          = db.relationship("Report",          back_populates="profile", cascade="all, delete-orphan")

    # ── RN17 — Compatibilidade sensorial ──────────────────────────────────────
    def compute_compatibility(self, sensory_profile: SensoryProfile) -> int:
        """
        Retorna uma pontuação de 0–100 indicando o quão compatível
        este perfil é com as necessidades sensoriais do usuário.
        Quanto mais sensível o usuário, mais importante que o ambiente seja
        calmo naquela dimensão.
        """
        if sensory_profile is None:
            return 50  # neutro quando não há perfil

        score = 100
        weight = 100 / 3  # três dimensões principais

        def deduct(user_sens, env_level):
            # user_sens: 1–5 (sensibilidade do usuário)
            # env_level: 1–5 (intensidade do ambiente, 1=melhor, 5=pior)
            if user_sens >= 4 and env_level >= 4:
                return weight * 0.8
            if user_sens >= 3 and env_level >= 4:
                return weight * 0.5
            if user_sens >= 4 and env_level == 3:
                return weight * 0.2
            return 0

        score -= deduct(sensory_profile.auditory_sensitivity, self.noise_level)
        score -= deduct(sensory_profile.visual_sensitivity,   self.light_level)
        score -= deduct(sensory_profile.movement_sensitivity, self.movement_level)

        return max(0, int(score))

    def to_dict(self, sensory_profile=None):
        compatibility = self.compute_compatibility(sensory_profile) if sensory_profile else None
        avg_rating = None
        if self.reviews:
            visible = [r for r in self.reviews if r.status == "approved"]
            if visible:
                avg_rating = round(sum(r.rating for r in visible) / len(visible), 1)

        return {
            "id":               self.id,
            "user_id":          self.user_id,
            "profile_type":     self.profile_type,
            "display_name":     self.display_name,
            "description":      self.description,
            "cover_url":        self.cover_url,
            "logo_url":         self.logo_url,
            "address":          self.address,
            "city":             self.city,
            "state":            self.state,
            "phone":            self.phone,
            "whatsapp":         self.whatsapp,
            "website":          self.website,
            "noise_level":      self.noise_level,
            "light_level":      self.light_level,
            "movement_level":   self.movement_level,
            "routine_notes":    self.routine_notes,
            "sensory_notes":    self.sensory_notes,
            "tea_verified":     self.tea_verified,
            "accepts_booking":  self.accepts_booking,
            "specialties":      [s.to_dict() for s in self.specialties],
            "sensory_features": [f.to_dict() for f in self.sensory_features],
            "avg_rating":       avg_rating,
            "review_count":     len([r for r in self.reviews if r.status == "approved"]),
            "compatibility":    compatibility,
            "created_at":       self.created_at.isoformat() if self.created_at else None,
            "last_info_update": self.last_info_update.isoformat() if self.last_info_update else None,
        }


# ─────────────────────────────────────────────
# RN07/RN08/RN09/RN10 — Avaliações
# ─────────────────────────────────────────────

class Review(db.Model):
    """
    Avaliação de um profissional ou estabelecimento.
    RN07  — Avaliações da comunidade
    RN08  — Prioridade para TEA/familiares
    RN09  — Autenticidade via hash blockchain-like
    RN10  — Histórico imutável (updates geram nova versão, não sobrescrevem)
    RN20  — Moderação
    """

    __tablename__ = "reviews"

    id          = db.Column(db.Integer, primary_key=True)
    profile_id  = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=False)
    author_id   = db.Column(db.Integer, db.ForeignKey("users.id"),    nullable=False)

    rating      = db.Column(db.Integer, nullable=False)   # 1–5
    title       = db.Column(db.String(150))
    body        = db.Column(db.Text, nullable=False)

    # Dimensões sensoriais específicas
    noise_rating     = db.Column(db.Integer)   # avaliação do ruído 1–5
    light_rating     = db.Column(db.Integer)
    movement_rating  = db.Column(db.Integer)
    staff_rating     = db.Column(db.Integer)   # preparo da equipe

    # RN08 — identifica se quem avalia tem TEA ou é familiar
    reviewer_role    = db.Column(db.String(30))   # copiado do user.role no momento da criação

    # RN09 — hash para autenticidade
    content_hash     = db.Column(db.String(64), nullable=False)

    # RN10 — versão (nova avaliação sobre a mesma relação gera nova linha, nunca update)
    version          = db.Column(db.Integer, default=1)
    previous_id      = db.Column(db.Integer, db.ForeignKey("reviews.id"), nullable=True)

    # RN20 — moderação
    # "pending" | "approved" | "rejected" | "flagged"
    status           = db.Column(db.String(20), default="pending")
    moderation_notes = db.Column(db.Text)

    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    profile  = db.relationship("Profile", back_populates="reviews")
    author   = db.relationship("User",    back_populates="reviews")
    reports  = db.relationship("Report",  back_populates="review", cascade="all, delete-orphan")

    @staticmethod
    def make_hash(author_id: int, profile_id: int, body: str, created_at: datetime) -> str:
        """Gera hash SHA-256 do conteúdo para garantir integridade (RN09)."""
        payload = f"{author_id}|{profile_id}|{body}|{created_at.isoformat()}"
        return hashlib.sha256(payload.encode()).hexdigest()

    def to_dict(self):
        return {
            "id":             self.id,
            "profile_id":     self.profile_id,
            "author":         {"id": self.author.id, "name": self.author.name, "role": self.author.role} if self.author else None,
            "rating":         self.rating,
            "title":          self.title,
            "body":           self.body,
            "noise_rating":   self.noise_rating,
            "light_rating":   self.light_rating,
            "movement_rating":self.movement_rating,
            "staff_rating":   self.staff_rating,
            "reviewer_role":  self.reviewer_role,
            "content_hash":   self.content_hash,
            "version":        self.version,
            "status":         self.status,
            "created_at":     self.created_at.isoformat() if self.created_at else None,
        }


# ─────────────────────────────────────────────
# RN16 — Agendamentos
# ─────────────────────────────────────────────

class Appointment(db.Model):
    """Agendamento entre usuário e perfil (RN16)."""

    __tablename__ = "appointments"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"),    nullable=False)
    profile_id   = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=False)

    date         = db.Column(db.Date,     nullable=False)
    time         = db.Column(db.Time,     nullable=False)
    service_desc = db.Column(db.String(200))
    notes        = db.Column(db.Text)

    # "pending" | "confirmed" | "cancelled" | "completed"
    status       = db.Column(db.String(20), default="pending")

    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user    = db.relationship("User",    back_populates="appointments")
    profile = db.relationship("Profile", back_populates="appointments")

    def to_dict(self):
        return {
            "id":           self.id,
            "user_id":      self.user_id,
            "profile_id":   self.profile_id,
            "profile_name": self.profile.display_name if self.profile else None,
            "date":         self.date.isoformat() if self.date else None,
            "time":         self.time.strftime("%H:%M") if self.time else None,
            "service_desc": self.service_desc,
            "notes":        self.notes,
            "status":       self.status,
            "created_at":   self.created_at.isoformat() if self.created_at else None,
        }


# ─────────────────────────────────────────────
# RN19/RN20 — Denúncias e moderação
# ─────────────────────────────────────────────

class Report(db.Model):
    """
    Denúncia de informação incorreta, avaliação inadequada ou estabelecimento.
    RN19 — Denúncia de informações incorretas
    RN20 — Moderação
    """

    __tablename__ = "reports"

    id           = db.Column(db.Integer, primary_key=True)
    reporter_id  = db.Column(db.Integer, db.ForeignKey("users.id"),    nullable=False)
    profile_id   = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=True)
    review_id    = db.Column(db.Integer, db.ForeignKey("reviews.id"),  nullable=True)

    # "false_info" | "offensive_review" | "mismatch" | "other"
    reason       = db.Column(db.String(50), nullable=False)
    description  = db.Column(db.Text, nullable=False)

    # "open" | "in_review" | "resolved" | "dismissed"
    status       = db.Column(db.String(20), default="open")
    resolution   = db.Column(db.Text)

    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at  = db.Column(db.DateTime)

    reporter = db.relationship("User",    back_populates="reports")
    profile  = db.relationship("Profile", back_populates="reports")
    review   = db.relationship("Review",  back_populates="reports")

    def to_dict(self):
        return {
            "id":          self.id,
            "reporter_id": self.reporter_id,
            "profile_id":  self.profile_id,
            "review_id":   self.review_id,
            "reason":      self.reason,
            "description": self.description,
            "status":      self.status,
            "created_at":  self.created_at.isoformat() if self.created_at else None,
        }


# ─────────────────────────────────────────────
# Notificações
# ─────────────────────────────────────────────

class Notification(db.Model):
    __tablename__ = "notifications"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title      = db.Column(db.String(150), nullable=False)
    body       = db.Column(db.Text)
    link       = db.Column(db.String(300))
    is_read    = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", backref="notifications")

    def to_dict(self):
        return {
            "id":         self.id,
            "title":      self.title,
            "body":       self.body,
            "link":       self.link,
            "is_read":    self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
