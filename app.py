"""
ConnecTEA — Backend Flask
Cobre todas as regras de negócio RN01–RN20
"""

import os
import hashlib
from datetime import datetime, date

from flask import Flask, jsonify, request, session, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from sqlalchemy import or_, func

from models import (
    db, User, SensoryNeed, SensoryProfile, Specialty,
    SensoryFeature, Profile, Review, Appointment, Report, Notification
)

# ─────────────────────────────────────────────
# Configuração
# ─────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, "static"),
    template_folder=os.path.join(BASE_DIR, "templates"),
)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "connectea-dev-secret-2025")
# Render usa "postgres://" mas SQLAlchemy exige "postgresql://"
_db_url = os.environ.get("DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'connectea.db')}")
if _db_url.startswith("postgres://"):
    _db_url = _db_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = _db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024   # 5 MB

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def ok(data=None, status=200, **extra):
    payload = {"ok": True}
    if data is not None:
        payload["data"] = data
    payload.update(extra)
    return jsonify(payload), status


def err(message, status=400):
    return jsonify({"ok": False, "error": message}), status


# ─────────────────────────────────────────────
# SPA — serve o frontend
# ─────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/manifest.json")
def manifest():
    return send_from_directory(app.static_folder, "manifest.json",
                               mimetype="application/manifest+json")


@app.route("/sw.js")
def service_worker():
    resp = send_from_directory(app.static_folder, "sw.js",
                               mimetype="application/javascript")
    resp.headers["Service-Worker-Allowed"] = "/"
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@app.route("/<path:path>")
def static_proxy(path):
    full = os.path.join(app.static_folder, path)
    if os.path.isfile(full):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, "index.html")


# ═══════════════════════════════════════════════════════════════════════
# AUTH  (RN01)
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/auth/register", methods=["POST"])
def register():
    """RN01 — Cadastro de usuários."""
    d = request.get_json(silent=True) or {}
    name     = (d.get("name") or "").strip()
    email    = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""
    role     = d.get("role", "community")

    if not name or not email or not password:
        return err("Nome, e-mail e senha são obrigatórios.")
    if len(password) < 6:
        return err("A senha deve ter ao menos 6 caracteres.")
    if role not in ("tea", "family", "professional", "establishment", "community"):
        return err("Tipo de conta inválido.")
    if User.query.filter_by(email=email).first():
        return err("Este e-mail já está cadastrado.")

    user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password),
        role=role,
        city=d.get("city", ""),
        state=d.get("state", ""),
    )
    db.session.add(user)
    db.session.flush()

    # Notificação de boas-vindas
    notif = Notification(
        user_id=user.id,
        title="Bem-vindo(a) ao ConnecTEA!",
        body="Seu cadastro foi realizado. Complete seu perfil sensorial para buscas personalizadas.",
    )
    db.session.add(notif)
    db.session.commit()

    login_user(user, remember=True)
    return ok(user.to_dict(), status=201)


@app.route("/api/auth/login", methods=["POST"])
def login():
    d = request.get_json(silent=True) or {}
    email    = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return err("E-mail ou senha incorretos.", 401)
    if not user.is_active:
        return err("Conta desativada. Entre em contato com o suporte.", 403)

    login_user(user, remember=True)
    return ok(user.to_dict())


@app.route("/api/auth/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return ok({"message": "Logout realizado."})


@app.route("/api/auth/me")
@login_required
def me():
    data = current_user.to_dict()
    if current_user.sensory_profile:
        data["sensory_profile"] = current_user.sensory_profile.to_dict()
    if current_user.profile:
        data["profile_id"] = current_user.profile.id
    notif_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    data["unread_notifications"] = notif_count
    return ok(data)


# ═══════════════════════════════════════════════════════════════════════
# PERFIL SENSORIAL  (RN02)
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/sensory-needs")
def list_sensory_needs():
    """Retorna catálogo de necessidades sensoriais."""
    needs = SensoryNeed.query.all()
    return ok([n.to_dict() for n in needs])


@app.route("/api/user/sensory-profile", methods=["GET", "PUT"])
@login_required
def sensory_profile():
    """RN02 — Leitura e atualização do perfil sensorial do usuário."""
    if request.method == "GET":
        sp = current_user.sensory_profile
        return ok(sp.to_dict() if sp else {})

    d = request.get_json(silent=True) or {}
    sp = current_user.sensory_profile
    if not sp:
        sp = SensoryProfile(user_id=current_user.id)
        db.session.add(sp)

    sp.auditory_sensitivity  = int(d.get("auditory_sensitivity",  sp.auditory_sensitivity  or 3))
    sp.visual_sensitivity    = int(d.get("visual_sensitivity",    sp.visual_sensitivity    or 3))
    sp.tactile_sensitivity   = int(d.get("tactile_sensitivity",   sp.tactile_sensitivity   or 3))
    sp.olfactory_sensitivity = int(d.get("olfactory_sensitivity", sp.olfactory_sensitivity or 3))
    sp.movement_sensitivity  = int(d.get("movement_sensitivity",  sp.movement_sensitivity  or 3))
    sp.communication_notes   = d.get("communication_notes", sp.communication_notes)
    sp.notes                 = d.get("notes", sp.notes)

    # Necessidades sensoriais selecionadas
    need_ids = d.get("need_ids", [])
    if need_ids is not None:
        needs = SensoryNeed.query.filter(SensoryNeed.id.in_(need_ids)).all()
        current_user.sensory_needs = needs

    db.session.commit()
    return ok(sp.to_dict())


# ═══════════════════════════════════════════════════════════════════════
# BUSCA  (RN03 / RN11 / RN14)
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/search")
def search():
    """
    RN03 — Busca personalizada por filtros sensoriais e de comunicação.
    RN11 — Recomendação baseada no perfil.
    RN14 — Priorização de acessibilidade.
    RN13 — Diferenciação entre profissionais e estabelecimentos.
    """
    q            = request.args.get("q", "").strip()
    profile_type = request.args.get("type")          # "professional" | "establishment"
    specialty_id = request.args.get("specialty_id", type=int)
    city         = request.args.get("city", "").strip()
    state        = request.args.get("state", "").strip()
    tea_verified = request.args.get("tea_verified")   # "1"
    noise_max    = request.args.get("noise_max",    type=int)
    light_max    = request.args.get("light_max",    type=int)
    movement_max = request.args.get("movement_max", type=int)
    feature_ids  = request.args.getlist("feature_ids", type=int)
    page         = request.args.get("page", 1, type=int)
    per_page     = request.args.get("per_page", 12, type=int)

    query = Profile.query.filter_by(is_active=True)

    # Filtros básicos
    if profile_type:
        query = query.filter(Profile.profile_type == profile_type)
    if city:
        query = query.filter(Profile.city.ilike(f"%{city}%"))
    if state:
        query = query.filter(Profile.state.ilike(f"%{state}%"))
    if tea_verified == "1":
        query = query.filter(Profile.tea_verified == True)

    # Texto livre
    if q:
        query = query.filter(
            or_(
                Profile.display_name.ilike(f"%{q}%"),
                Profile.description.ilike(f"%{q}%"),
                Profile.city.ilike(f"%{q}%"),
            )
        )

    # Filtros sensoriais (RN03)
    if noise_max:
        query = query.filter(Profile.noise_level <= noise_max)
    if light_max:
        query = query.filter(Profile.light_level <= light_max)
    if movement_max:
        query = query.filter(Profile.movement_level <= movement_max)

    # Especialidade
    if specialty_id:
        query = query.filter(Profile.specialties.any(Specialty.id == specialty_id))

    # Características sensoriais
    for fid in feature_ids:
        query = query.filter(Profile.sensory_features.any(SensoryFeature.id == fid))

    profiles = query.all()

    # RN11 / RN14 — Calcula compatibilidade e ordena
    sp = current_user.sensory_profile if current_user.is_authenticated else None
    results = []
    for p in profiles:
        d = p.to_dict(sensory_profile=sp)
        results.append(d)

    # Ordena: verificados primeiro, depois por compatibilidade desc, depois por avaliação
    results.sort(key=lambda x: (
        -int(x.get("tea_verified", False)),
        -(x.get("compatibility") or 0),
        -(x.get("avg_rating") or 0),
    ))

    # Paginação manual
    total = len(results)
    start = (page - 1) * per_page
    end   = start + per_page
    paginated = results[start:end]

    return ok(paginated, total=total, page=page, per_page=per_page, pages=(total + per_page - 1) // per_page)


# ═══════════════════════════════════════════════════════════════════════
# ESPECIALIDADES / FEATURES  (para filtros)
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/specialties")
def list_specialties():
    return ok([s.to_dict() for s in Specialty.query.order_by(Specialty.name).all()])


@app.route("/api/sensory-features")
def list_sensory_features():
    return ok([f.to_dict() for f in SensoryFeature.query.all()])


# ═══════════════════════════════════════════════════════════════════════
# PERFIS PÚBLICOS  (RN05 / RN12 / RN13)
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/profiles/<int:profile_id>")
def get_profile(profile_id):
    """RN12 — Informações completas e transparentes do perfil."""
    p  = db.session.get(Profile, profile_id)
    if not p or not p.is_active:
        return err("Perfil não encontrado.", 404)
    sp = current_user.sensory_profile if current_user.is_authenticated else None
    return ok(p.to_dict(sensory_profile=sp))


@app.route("/api/profiles", methods=["POST"])
@login_required
def create_profile():
    """RN05 — Cadastro de profissionais e estabelecimentos."""
    if current_user.profile:
        return err("Você já possui um perfil cadastrado.")

    d = request.get_json(silent=True) or {}
    profile_type = d.get("profile_type")
    if profile_type not in ("professional", "establishment"):
        return err("Tipo de perfil inválido.")

    p = Profile(
        user_id=current_user.id,
        profile_type=profile_type,
        display_name=d.get("display_name", current_user.name),
        description=d.get("description", ""),
        address=d.get("address", ""),
        city=d.get("city", current_user.city or ""),
        state=d.get("state", current_user.state or ""),
        zip_code=d.get("zip_code", ""),
        phone=d.get("phone", current_user.phone or ""),
        whatsapp=d.get("whatsapp", ""),
        website=d.get("website", ""),
        noise_level=int(d.get("noise_level", 3)),
        light_level=int(d.get("light_level", 3)),
        movement_level=int(d.get("movement_level", 3)),
        routine_notes=d.get("routine_notes", ""),
        sensory_notes=d.get("sensory_notes", ""),
        accepts_booking=bool(d.get("accepts_booking", False)),
    )

    specialty_ids = d.get("specialty_ids", [])
    if specialty_ids:
        p.specialties = Specialty.query.filter(Specialty.id.in_(specialty_ids)).all()

    feature_ids = d.get("feature_ids", [])
    if feature_ids:
        p.sensory_features = SensoryFeature.query.filter(SensoryFeature.id.in_(feature_ids)).all()

    db.session.add(p)
    db.session.commit()
    return ok(p.to_dict(), status=201)


@app.route("/api/profiles/<int:profile_id>", methods=["PUT"])
@login_required
def update_profile(profile_id):
    """RN18 — Atualização das informações do perfil."""
    p = db.session.get(Profile, profile_id)
    if not p:
        return err("Perfil não encontrado.", 404)
    if p.user_id != current_user.id and current_user.role != "admin":
        return err("Sem permissão.", 403)

    d = request.get_json(silent=True) or {}
    updatable = [
        "display_name", "description", "address", "city", "state", "zip_code",
        "phone", "whatsapp", "website", "noise_level", "light_level",
        "movement_level", "routine_notes", "sensory_notes", "accepts_booking"
    ]
    for field in updatable:
        if field in d:
            setattr(p, field, d[field])

    specialty_ids = d.get("specialty_ids")
    if specialty_ids is not None:
        p.specialties = Specialty.query.filter(Specialty.id.in_(specialty_ids)).all()

    feature_ids = d.get("feature_ids")
    if feature_ids is not None:
        p.sensory_features = SensoryFeature.query.filter(SensoryFeature.id.in_(feature_ids)).all()

    p.last_info_update = datetime.utcnow()
    db.session.commit()
    return ok(p.to_dict())


@app.route("/api/profiles/<int:profile_id>/verify", methods=["POST"])
@login_required
def verify_profile(profile_id):
    """RN06 / RN15 — Concessão do Selo TEA (apenas admin)."""
    if current_user.role != "admin":
        return err("Apenas administradores podem verificar perfis.", 403)

    p = db.session.get(Profile, profile_id)
    if not p:
        return err("Perfil não encontrado.", 404)

    p.tea_verified = True
    p.verified_at  = datetime.utcnow()
    p.verified_by  = current_user.id
    db.session.commit()

    notif = Notification(
        user_id=p.user_id,
        title="Perfil verificado ✓",
        body="Sua formação foi verificada pela equipe ConnecTEA. Você agora possui o Selo TEA!",
    )
    db.session.add(notif)
    db.session.commit()
    return ok({"message": "Perfil verificado com sucesso."})


@app.route("/api/profiles/<int:profile_id>/upload-doc", methods=["POST"])
@login_required
def upload_verification_doc(profile_id):
    """RN15 — Envio de documento para verificação."""
    p = db.session.get(Profile, profile_id)
    if not p or p.user_id != current_user.id:
        return err("Sem permissão.", 403)

    if "file" not in request.files:
        return err("Nenhum arquivo enviado.")

    f = request.files["file"]
    if f.filename == "" or not allowed_file(f.filename):
        return err("Formato de arquivo inválido. Use PNG, JPG ou PDF.")

    filename = secure_filename(f"{profile_id}_{f.filename}")
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    f.save(path)
    p.verification_doc = filename
    db.session.commit()
    return ok({"filename": filename})


# ═══════════════════════════════════════════════════════════════════════
# AVALIAÇÕES  (RN07 / RN08 / RN09 / RN10 / RN20)
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/profiles/<int:profile_id>/reviews")
def list_reviews(profile_id):
    """RN07 / RN08 — Lista avaliações aprovadas, priorizando TEA/familiares."""
    p = db.session.get(Profile, profile_id)
    if not p:
        return err("Perfil não encontrado.", 404)

    reviews = (
        Review.query
        .filter_by(profile_id=profile_id, status="approved")
        .order_by(
            # RN08: prioriza TEA e familiares no topo
            db.case(
                (Review.reviewer_role == "tea",    0),
                (Review.reviewer_role == "family", 1),
                else_=2
            ),
            Review.created_at.desc()
        )
        .all()
    )
    return ok([r.to_dict() for r in reviews])


@app.route("/api/profiles/<int:profile_id>/reviews", methods=["POST"])
@login_required
def create_review(profile_id):
    """RN07 / RN09 / RN10 — Cria nova avaliação com hash de integridade."""
    p = db.session.get(Profile, profile_id)
    if not p or not p.is_active:
        return err("Perfil não encontrado.", 404)

    d = request.get_json(silent=True) or {}
    rating = int(d.get("rating", 0))
    body   = (d.get("body") or "").strip()

    if not (1 <= rating <= 5):
        return err("A nota deve ser entre 1 e 5.")
    if len(body) < 10:
        return err("A avaliação deve ter pelo menos 10 caracteres.")

    # RN20 — verificação básica (palavras ofensivas proibidas)
    BLOCKED = ["xingamento", "idiota", "burro", "lixo", "imbecil"]
    if any(w in body.lower() for w in BLOCKED):
        return err("Sua avaliação contém termos inadequados. Por favor, revise o texto.")

    now = datetime.utcnow()
    content_hash = hashlib.sha256(
        f"{current_user.id}|{profile_id}|{body}|{now.isoformat()}".encode()
    ).hexdigest()

    review = Review(
        profile_id=profile_id,
        author_id=current_user.id,
        rating=rating,
        title=(d.get("title") or "").strip() or None,
        body=body,
        noise_rating=d.get("noise_rating"),
        light_rating=d.get("light_rating"),
        movement_rating=d.get("movement_rating"),
        staff_rating=d.get("staff_rating"),
        reviewer_role=current_user.role,
        content_hash=content_hash,
        status="pending",  # passa pela moderação
    )
    db.session.add(review)

    # Auto-aprova avaliações de usuários TEA e familiares (RN08)
    if current_user.role in ("tea", "family"):
        review.status = "approved"

    db.session.commit()

    # Notifica o dono do perfil
    notif = Notification(
        user_id=p.user_id,
        title="Nova avaliação recebida",
        body=f"{current_user.name} avaliou seu perfil com {rating} estrela(s).",
        link=f"/perfil/{profile_id}",
    )
    db.session.add(notif)
    db.session.commit()
    return ok(review.to_dict(), status=201)


@app.route("/api/reviews/<int:review_id>/moderate", methods=["POST"])
@login_required
def moderate_review(review_id):
    """RN20 — Moderação de avaliações (apenas admin)."""
    if current_user.role != "admin":
        return err("Sem permissão.", 403)

    r = db.session.get(Review, review_id)
    if not r:
        return err("Avaliação não encontrada.", 404)

    d = request.get_json(silent=True) or {}
    status = d.get("status")
    if status not in ("approved", "rejected", "flagged"):
        return err("Status inválido.")

    # RN10 — não apaga, apenas muda status (histórico preservado)
    r.status           = status
    r.moderation_notes = d.get("notes", "")
    db.session.commit()
    return ok(r.to_dict())


# ═══════════════════════════════════════════════════════════════════════
# AGENDAMENTOS  (RN16)
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/profiles/<int:profile_id>/appointments", methods=["POST"])
@login_required
def create_appointment(profile_id):
    """RN16 — Solicita agendamento."""
    p = db.session.get(Profile, profile_id)
    if not p or not p.is_active:
        return err("Perfil não encontrado.", 404)
    if not p.accepts_booking:
        return err("Este perfil não aceita agendamentos pela plataforma.")

    d = request.get_json(silent=True) or {}
    try:
        appt_date = date.fromisoformat(d.get("date", ""))
        appt_time = datetime.strptime(d.get("time", ""), "%H:%M").time()
    except (ValueError, TypeError):
        return err("Data ou horário inválidos. Use formato YYYY-MM-DD e HH:MM.")

    appt = Appointment(
        user_id=current_user.id,
        profile_id=profile_id,
        date=appt_date,
        time=appt_time,
        service_desc=d.get("service_desc", ""),
        notes=d.get("notes", ""),
    )
    db.session.add(appt)

    notif = Notification(
        user_id=p.user_id,
        title="Novo agendamento solicitado",
        body=f"{current_user.name} solicitou um agendamento para {appt_date.strftime('%d/%m/%Y')} às {d.get('time')}.",
        link=f"/agenda",
    )
    db.session.add(notif)
    db.session.commit()
    return ok(appt.to_dict(), status=201)


@app.route("/api/appointments")
@login_required
def my_appointments():
    """Agendamentos do usuário logado."""
    appts = (
        Appointment.query
        .filter_by(user_id=current_user.id)
        .order_by(Appointment.date.desc(), Appointment.time.desc())
        .all()
    )
    return ok([a.to_dict() for a in appts])


@app.route("/api/appointments/<int:appt_id>/status", methods=["PUT"])
@login_required
def update_appointment_status(appt_id):
    """Confirma, cancela ou conclui um agendamento."""
    appt = db.session.get(Appointment, appt_id)
    if not appt:
        return err("Agendamento não encontrado.", 404)

    is_owner     = appt.user_id == current_user.id
    is_provider  = appt.profile and appt.profile.user_id == current_user.id
    if not (is_owner or is_provider or current_user.role == "admin"):
        return err("Sem permissão.", 403)

    d      = request.get_json(silent=True) or {}
    status = d.get("status")
    if status not in ("confirmed", "cancelled", "completed"):
        return err("Status inválido.")

    appt.status = status
    db.session.commit()
    return ok(appt.to_dict())


# ═══════════════════════════════════════════════════════════════════════
# DENÚNCIAS  (RN19 / RN20)
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/reports", methods=["POST"])
@login_required
def create_report():
    """RN19 — Denuncia informação incorreta, avaliação inadequada ou estabelecimento."""
    d = request.get_json(silent=True) or {}
    reason      = d.get("reason")
    description = (d.get("description") or "").strip()
    profile_id  = d.get("profile_id")
    review_id   = d.get("review_id")

    if reason not in ("false_info", "offensive_review", "mismatch", "other"):
        return err("Motivo de denúncia inválido.")
    if len(description) < 10:
        return err("Descreva o problema com pelo menos 10 caracteres.")
    if not profile_id and not review_id:
        return err("Informe o perfil ou avaliação que está sendo denunciada.")

    report = Report(
        reporter_id=current_user.id,
        profile_id=profile_id,
        review_id=review_id,
        reason=reason,
        description=description,
    )
    db.session.add(report)
    db.session.commit()

    # Notifica admins
    admins = User.query.filter_by(role="admin").all()
    for admin in admins:
        notif = Notification(
            user_id=admin.id,
            title="Nova denúncia recebida",
            body=f"Motivo: {reason}. Descrição: {description[:80]}...",
        )
        db.session.add(notif)
    db.session.commit()
    return ok(report.to_dict(), status=201)


@app.route("/api/reports")
@login_required
def list_reports():
    """Lista denúncias (admin)."""
    if current_user.role != "admin":
        return err("Sem permissão.", 403)

    reports = Report.query.order_by(Report.created_at.desc()).all()
    return ok([r.to_dict() for r in reports])


@app.route("/api/reports/<int:report_id>", methods=["PUT"])
@login_required
def resolve_report(report_id):
    """RN20 — Resolve uma denúncia."""
    if current_user.role != "admin":
        return err("Sem permissão.", 403)

    report = db.session.get(Report, report_id)
    if not report:
        return err("Denúncia não encontrada.", 404)

    d = request.get_json(silent=True) or {}
    status = d.get("status")
    if status not in ("in_review", "resolved", "dismissed"):
        return err("Status inválido.")

    report.status     = status
    report.resolution = d.get("resolution", "")
    if status == "resolved":
        report.resolved_at = datetime.utcnow()
    db.session.commit()
    return ok(report.to_dict())


# ═══════════════════════════════════════════════════════════════════════
# NOTIFICAÇÕES
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/notifications")
@login_required
def list_notifications():
    notifs = (
        Notification.query
        .filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(50)
        .all()
    )
    return ok([n.to_dict() for n in notifs])


@app.route("/api/notifications/read-all", methods=["POST"])
@login_required
def mark_all_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return ok({"message": "Notificações marcadas como lidas."})


# ═══════════════════════════════════════════════════════════════════════
# PERFIL DO USUÁRIO
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/user/profile", methods=["PUT"])
@login_required
def update_user_profile():
    d = request.get_json(silent=True) or {}
    updatable = ["name", "bio", "phone", "city", "state"]
    for field in updatable:
        if field in d:
            setattr(current_user, field, d[field])
    db.session.commit()
    return ok(current_user.to_dict())


# ═══════════════════════════════════════════════════════════════════════
# DASHBOARD DO ADMIN
# ═══════════════════════════════════════════════════════════════════════

@app.route("/api/stats")
def public_stats():
    """Estatísticas públicas da plataforma (sem autenticação)."""
    return ok({
        "profiles":     Profile.query.filter_by(is_active=True).count(),
        "tea_verified": Profile.query.filter_by(tea_verified=True, is_active=True).count(),
        "reviews":      Review.query.filter_by(status="approved").count(),
    })


@app.route("/api/admin/stats")
@login_required
def admin_stats():
    if current_user.role != "admin":
        return err("Sem permissão.", 403)

    return ok({
        "users":           User.query.count(),
        "profiles":        Profile.query.count(),
        "tea_verified":    Profile.query.filter_by(tea_verified=True).count(),
        "reviews_pending": Review.query.filter_by(status="pending").count(),
        "reports_open":    Report.query.filter_by(status="open").count(),
        "appointments":    Appointment.query.count(),
    })


@app.route("/api/admin/pending-reviews")
@login_required
def admin_pending_reviews():
    if current_user.role != "admin":
        return err("Sem permissão.", 403)
    reviews = Review.query.filter_by(status="pending").order_by(Review.created_at).all()
    return ok([r.to_dict() for r in reviews])


# ═══════════════════════════════════════════════════════════════════════
# INICIALIZAÇÃO
# ═══════════════════════════════════════════════════════════════════════

with app.app_context():
    db.create_all()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV", "development") == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)
