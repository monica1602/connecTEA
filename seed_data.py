"""
ConnecTEA — Dados iniciais para popular o banco de desenvolvimento.
Execute: python seed_data.py
"""

from app import app, db
from models import (
    User, SensoryNeed, SensoryProfile, Specialty,
    SensoryFeature, Profile, Review, Notification
)
from werkzeug.security import generate_password_hash
from datetime import datetime, date, time as dtime
import hashlib


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ── Necessidades sensoriais ─────────────────────────────────────────
        needs = [
            SensoryNeed(category="auditory",      label="Sensibilidade a ruídos altos",      icon="ear",         description="Dificuldade com sons intensos e ambientes barulhentos"),
            SensoryNeed(category="auditory",      label="Sensibilidade a sons inesperados",   icon="bell-slash",  description="Reação intensa a barulhos repentinos"),
            SensoryNeed(category="visual",        label="Sensibilidade a luzes fortes",        icon="sun",         description="Dificuldade com iluminação intensa ou fluorescente"),
            SensoryNeed(category="visual",        label="Sensibilidade a estímulos visuais",   icon="eye-slash",   description="Dificuldade com ambientes muito coloridos ou agitados visualmente"),
            SensoryNeed(category="tactile",       label="Sensibilidade ao toque",              icon="hand",        description="Desconforto com contato físico inesperado"),
            SensoryNeed(category="tactile",       label="Sensibilidade a texturas",            icon="grip",        description="Dificuldade com certas texturas de tecido ou superfície"),
            SensoryNeed(category="olfactory",     label="Sensibilidade a odores",              icon="wind",        description="Reação intensa a perfumes ou odores fortes"),
            SensoryNeed(category="movement",      label="Necessidade de movimento constante",  icon="activity",    description="Necessidade de se mover para regular o sistema nervoso"),
            SensoryNeed(category="communication", label="Comunicação alternativa / aumentativa", icon="message-circle", description="Uso de CAA, pictogramas ou outros recursos de comunicação"),
            SensoryNeed(category="communication", label="Preferência por rotina previsível",   icon="calendar",    description="Necessidade de saber antecipadamente o que vai acontecer"),
        ]
        db.session.add_all(needs)

        # ── Características sensoriais de estabelecimentos ──────────────────
        features = [
            SensoryFeature(category="noise",    label="Ambiente silencioso",          icon="volume-x",      description="Nível de ruído baixo, ideal para hipersensibilidade auditiva"),
            SensoryFeature(category="noise",    label="Música ambiente suave",         icon="music",         description="Música baixa e calma, sem ruídos altos"),
            SensoryFeature(category="noise",    label="Horário reservado silencioso",  icon="clock",         description="Horários especiais com menor nível de ruído"),
            SensoryFeature(category="light",    label="Iluminação suave",              icon="sun",           description="Luz difusa, sem fluorescentes ou LEDs muito intensos"),
            SensoryFeature(category="light",    label="Cortinas para controle de luz", icon="layout",        description="Possibilidade de controlar a entrada de luz natural"),
            SensoryFeature(category="movement", label="Ambiente calmo e pouco movimentado", icon="shield",   description="Fluxo de pessoas reduzido"),
            SensoryFeature(category="movement", label="Sala de espera tranquila",      icon="sofa",          description="Espaço de espera com baixa estimulação"),
            SensoryFeature(category="routine",  label="Rotina estruturada e previsível", icon="list",        description="Procedimentos claros e sem surpresas"),
            SensoryFeature(category="routine",  label="Agenda antecipada enviada",     icon="send",          description="Envio prévio do que vai acontecer no atendimento"),
            SensoryFeature(category="other",    label="Equipe treinada em TEA",        icon="users",         description="Profissionais com capacitação específica para atendimento TEA"),
            SensoryFeature(category="other",    label="Comunicação alternativa disponível", icon="message-square", description="Uso de pictogramas ou outros recursos de CAA"),
            SensoryFeature(category="other",    label="Espaço sensorial / sala calma", icon="home",          description="Sala reservada para regulação sensorial"),
            SensoryFeature(category="other",    label="Atendimento domiciliar disponível", icon="map-pin",   description="Possibilidade de atendimento em casa"),
            SensoryFeature(category="other",    label="Sem perfume / ambiente neutro", icon="wind",          description="Equipe sem uso de perfumes fortes"),
        ]
        db.session.add_all(features)

        # ── Especialidades ──────────────────────────────────────────────────
        specialties = [
            Specialty(name="Psicologia",                icon="brain"),
            Specialty(name="Fonoaudiologia",             icon="mic"),
            Specialty(name="Terapia Ocupacional",        icon="tool"),
            Specialty(name="Fisioterapia",               icon="activity"),
            Specialty(name="Neurologia",                 icon="zap"),
            Specialty(name="Nutrição",                   icon="heart"),
            Specialty(name="Odontologia",                icon="smile"),
            Specialty(name="ABA / Análise do Comportamento", icon="bar-chart"),
            Specialty(name="Educação Especial",          icon="book-open"),
            Specialty(name="Salão de Beleza",            icon="scissors"),
            Specialty(name="Restaurante",                icon="coffee"),
            Specialty(name="Academia / Atividade Física",icon="dumbbell"),
            Specialty(name="Escola / Centro Educacional",icon="book"),
            Specialty(name="Clínica Multidisciplinar",   icon="plus-circle"),
            Specialty(name="Espaço de Lazer",            icon="star"),
        ]
        db.session.add_all(specialties)
        db.session.commit()

        # ── Usuários demo ───────────────────────────────────────────────────
        admin = User(
            name="Admin ConnecTEA",
            email="admin@connectea.com.br",
            password_hash=generate_password_hash("admin123"),
            role="admin",
            city="São Paulo", state="SP",
        )

        maria = User(
            name="Maria Oliveira",
            email="maria@email.com",
            password_hash=generate_password_hash("senha123"),
            role="family",
            bio="Mãe do Lucas, 8 anos, com TEA nível 2. Sempre em busca de profissionais preparados.",
            city="São Paulo", state="SP",
        )

        joao = User(
            name="João Pedro Silva",
            email="joao@email.com",
            password_hash=generate_password_hash("senha123"),
            role="tea",
            bio="Tenho TEA e trabalho como desenvolvedor. Compartilho experiências de lugares acessíveis.",
            city="Campinas", state="SP",
        )

        ana = User(
            name="Ana Paula Souza",
            email="ana@email.com",
            password_hash=generate_password_hash("senha123"),
            role="professional",
            bio="Psicóloga especializada em TEA com 10 anos de experiência.",
            city="São Paulo", state="SP",
        )

        clinica_user = User(
            name="Clínica Inclusão",
            email="clinica@inclusao.com.br",
            password_hash=generate_password_hash("senha123"),
            role="establishment",
            city="São Paulo", state="SP",
        )

        salao_user = User(
            name="Salão Aconchego",
            email="salao@aconchego.com.br",
            password_hash=generate_password_hash("senha123"),
            role="establishment",
            city="São Paulo", state="SP",
        )

        rest_user = User(
            name="Restaurante Sabor e Calma",
            email="contato@saborcalma.com.br",
            password_hash=generate_password_hash("senha123"),
            role="establishment",
            city="São Paulo", state="SP",
        )

        fisio_user = User(
            name="Carlos Mendes",
            email="carlos@fisio.com.br",
            password_hash=generate_password_hash("senha123"),
            role="professional",
            city="São Paulo", state="SP",
        )

        db.session.add_all([admin, maria, joao, ana, clinica_user, salao_user, rest_user, fisio_user])
        db.session.commit()

        # ── Perfis sensoriais dos usuários ──────────────────────────────────
        maria_sensory = SensoryProfile(
            user_id=maria.id,
            auditory_sensitivity=5,
            visual_sensitivity=3,
            tactile_sensitivity=4,
            olfactory_sensitivity=3,
            movement_sensitivity=2,
            communication_notes="Lucas usa comunicação verbal com suporte de pictogramas.",
            notes="O Lucas reage muito mal a ruídos altos e inesperados.",
        )
        maria.sensory_needs.append(needs[0])
        maria.sensory_needs.append(needs[1])
        maria.sensory_needs.append(needs[4])

        joao_sensory = SensoryProfile(
            user_id=joao.id,
            auditory_sensitivity=4,
            visual_sensitivity=4,
            tactile_sensitivity=3,
            olfactory_sensitivity=5,
            movement_sensitivity=2,
            communication_notes="Comunicação verbal fluente. Prefiro e-mail a telefone.",
            notes="Muito sensível a odores fortes. Ambientes fluorescentes me cansam muito.",
        )
        joao.sensory_needs.append(needs[0])
        joao.sensory_needs.append(needs[2])
        joao.sensory_needs.append(needs[6])

        db.session.add_all([maria_sensory, joao_sensory])
        db.session.commit()

        # ── Perfis públicos ──────────────────────────────────────────────────
        f = {feat.label: feat for feat in features}
        s = {spec.name: spec for spec in specialties}

        # Psicóloga Ana
        ana_profile = Profile(
            user_id=ana.id,
            profile_type="professional",
            display_name="Dra. Ana Paula Souza — Psicóloga TEA",
            description=(
                "Psicóloga com pós-graduação em neuropsicologia e especialização em TEA. "
                "Atendimento individual para crianças, adolescentes e adultos com TEA. "
                "Utilizo abordagens baseadas em evidências e comunicação aumentativa quando necessário."
            ),
            address="Rua Augusta, 1200 — Consolação",
            city="São Paulo", state="SP", zip_code="01305-100",
            phone="(11) 99999-0001", whatsapp="11999990001",
            noise_level=1, light_level=2, movement_level=1,
            routine_notes="Agenda enviada com antecedência. Sala preparada antes da chegada do paciente.",
            sensory_notes="Sala sem odores, iluminação regulável, brinquedos sensoriais disponíveis.",
            tea_verified=True,
            verified_at=datetime(2025, 3, 10),
            accepts_booking=True,
            is_active=True,
        )
        ana_profile.specialties   = []
        ana_profile.sensory_features = []

        # Clínica Multidisciplinar
        clinica_profile = Profile(
            user_id=clinica_user.id,
            profile_type="establishment",
            display_name="Clínica Inclusão — Atendimento Multidisciplinar TEA",
            description=(
                "Clínica multidisciplinar especializada no atendimento de pessoas com TEA e outras "
                "condições do neurodesenvolvimento. Equipe com psicólogos, fonoaudiólogos, terapeutas "
                "ocupacionais e professores de educação especial. Sala de integração sensorial disponível."
            ),
            address="Av. Paulista, 900 — Bela Vista",
            city="São Paulo", state="SP", zip_code="01310-100",
            phone="(11) 3333-4444", whatsapp="11933334444",
            website="https://clinicainclusao.com.br",
            noise_level=1, light_level=2, movement_level=2,
            routine_notes="Recepção adaptada com painéis de rotina visual. Agendamentos com confirmação antecipada.",
            sensory_notes="Sala sensorial equipada. Equipe toda treinada em TEA.",
            tea_verified=True,
            verified_at=datetime(2025, 1, 15),
            accepts_booking=True,
            is_active=True,
        )
        clinica_profile.specialties = []
        clinica_profile.sensory_features = []

        # Salão de Beleza
        salao_profile = Profile(
            user_id=salao_user.id,
            profile_type="establishment",
            display_name="Salão Aconchego — Corte Inclusivo",
            description=(
                "Salão de beleza que oferece atendimento especializado para pessoas com TEA. "
                "Horários exclusivos com baixo movimento, sem música alta, profissionais treinados "
                "para adaptar o serviço às necessidades individuais. Nunca usamos perfumes fortes."
            ),
            address="Rua dos Pinheiros, 450 — Pinheiros",
            city="São Paulo", state="SP", zip_code="05422-010",
            phone="(11) 98888-7777", whatsapp="11988887777",
            noise_level=2, light_level=2, movement_level=2,
            routine_notes="Visita prévia de ambientação disponível. Procedimento explicado passo a passo.",
            sensory_notes="Tesouras silenciosas, cadeira adaptada, sem espelhos diretos se necessário.",
            tea_verified=False,
            accepts_booking=True,
            is_active=True,
        )
        salao_profile.specialties = []
        salao_profile.sensory_features = []

        # Restaurante
        rest_profile = Profile(
            user_id=rest_user.id,
            profile_type="establishment",
            display_name="Sabor e Calma — Restaurante Acessível",
            description=(
                "Restaurante familiar com ambiente tranquilo, cardápio visual com fotos e sem ambiguidades. "
                "Atendimento paciente e sem pressa. Mesa reservada em área mais silenciosa para quem precisar. "
                "Não usamos música alta e nossa equipe passou por treinamento inclusivo."
            ),
            address="Rua Oscar Freire, 200 — Jardins",
            city="São Paulo", state="SP", zip_code="01426-001",
            phone="(11) 97777-5555", whatsapp="11977775555",
            noise_level=2, light_level=2, movement_level=2,
            routine_notes="Cardápio visual disponível. Mesas reservadas antecipadamente para necessidades especiais.",
            sensory_notes="Sem música alta. Iluminação aquecida. Entrada sem degraus.",
            tea_verified=False,
            accepts_booking=True,
            is_active=True,
        )
        rest_profile.specialties = []
        rest_profile.sensory_features = []

        # Fisioterapeuta
        fisio_profile = Profile(
            user_id=fisio_user.id,
            profile_type="professional",
            display_name="Carlos Mendes — Fisioterapeuta Especializado TEA",
            description=(
                "Fisioterapeuta com especialização em integração sensorial e atendimento a pessoas com TEA. "
                "Trabalho com técnicas de regulação sensorial, integração vestibular e proprioceptiva. "
                "Atendimento domiciliar disponível."
            ),
            address="Rua Vergueiro, 3200 — Vila Mariana",
            city="São Paulo", state="SP", zip_code="04101-300",
            phone="(11) 96666-4444", whatsapp="11966664444",
            noise_level=1, light_level=2, movement_level=1,
            routine_notes="Rotina de atendimento enviada por escrito antes da sessão.",
            sensory_notes="Equipamentos sensoriais (balança, rolo, plataforma vibratória). Sem odores no consultório.",
            tea_verified=True,
            verified_at=datetime(2025, 6, 20),
            accepts_booking=True,
            is_active=True,
        )
        fisio_profile.specialties = []
        fisio_profile.sensory_features = []

        # Adiciona perfis antes de configurar relações M2M para evitar SAWarning
        db.session.add_all([ana_profile, clinica_profile, salao_profile, rest_profile, fisio_profile])
        db.session.flush()  # obtém IDs sem commitar

        ana_profile.specialties        = [s["Psicologia"]]
        ana_profile.sensory_features   = [f["Ambiente silencioso"], f["Iluminação suave"], f["Rotina estruturada e previsível"], f["Agenda antecipada enviada"], f["Equipe treinada em TEA"], f["Sem perfume / ambiente neutro"]]
        clinica_profile.specialties    = [s["Psicologia"], s["Fonoaudiologia"], s["Terapia Ocupacional"], s["Clínica Multidisciplinar"]]
        clinica_profile.sensory_features = [f["Ambiente silencioso"], f["Iluminação suave"], f["Sala de espera tranquila"], f["Rotina estruturada e previsível"], f["Equipe treinada em TEA"], f["Comunicação alternativa disponível"], f["Espaço sensorial / sala calma"], f["Sem perfume / ambiente neutro"]]
        salao_profile.specialties      = [s["Salão de Beleza"]]
        salao_profile.sensory_features = [f["Horário reservado silencioso"], f["Iluminação suave"], f["Ambiente calmo e pouco movimentado"], f["Equipe treinada em TEA"], f["Sem perfume / ambiente neutro"], f["Agenda antecipada enviada"]]
        rest_profile.specialties       = [s["Restaurante"]]
        rest_profile.sensory_features  = [f["Música ambiente suave"], f["Iluminação suave"], f["Ambiente calmo e pouco movimentado"], f["Equipe treinada em TEA"], f["Rotina estruturada e previsível"]]
        fisio_profile.specialties      = [s["Fisioterapia"], s["Terapia Ocupacional"]]
        fisio_profile.sensory_features = [f["Ambiente silencioso"], f["Iluminação suave"], f["Rotina estruturada e previsível"], f["Agenda antecipada enviada"], f["Equipe treinada em TEA"], f["Atendimento domiciliar disponível"], f["Sem perfume / ambiente neutro"]]

        db.session.commit()

        # ── Avaliações ───────────────────────────────────────────────────────
        def make_review(author, profile, rating, title, body,
                        noise_r=None, light_r=None, move_r=None, staff_r=None):
            now = datetime.utcnow()
            h = hashlib.sha256(f"{author.id}|{profile.id}|{body}|{now.isoformat()}".encode()).hexdigest()
            return Review(
                profile_id=profile.id,
                author_id=author.id,
                rating=rating, title=title, body=body,
                noise_rating=noise_r, light_rating=light_r,
                movement_rating=move_r, staff_rating=staff_r,
                reviewer_role=author.role,
                content_hash=h,
                status="approved",
            )

        reviews = [
            make_review(maria, ana_profile, 5, "Transformou a vida do meu filho",
                "A Dra. Ana é incrível. Ela entende cada detalhe das necessidades do Lucas e adapta tudo. "
                "A sala é silenciosa, não tem cheiro forte, e ela manda a agenda por escrito antes. "
                "Recomendo de olhos fechados para qualquer família.",
                noise_r=1, light_r=2, move_r=1, staff_r=5),
            make_review(joao, ana_profile, 5, "Finalmente uma psicóloga que me entende",
                "Depois de anos tentando terapia em lugares barulhentos e desorganizados, encontrei a Dra. Ana. "
                "Ela nunca usa perfume, a luz é regulável, e ela me dá a estrutura que preciso.",
                noise_r=1, light_r=1, move_r=1, staff_r=5),
            make_review(maria, clinica_profile, 5, "Clínica referência em São Paulo",
                "A Clínica Inclusão tem tudo que precisamos. Sala sensorial incrível, equipe super preparada. "
                "O Lucas foi pela primeira vez sem chorar! É a melhor clínica que encontramos.",
                noise_r=1, light_r=2, move_r=2, staff_r=5),
            make_review(joao, salao_profile, 4, "Corte de cabelo sem trauma",
                "Finalmente consigo cortar o cabelo sem entrar em colapso. Eles deixam eu chegar cedo, "
                "antes de movimentar, sem música, e explicam cada passo. O único ponto é que às vezes "
                "os espelhos refletem bastante luz, mas é fácil de resolver pedindo para ajustar.",
                noise_r=2, light_r=3, move_r=2, staff_r=4),
            make_review(maria, rest_profile, 4, "Ótima opção para almoço em família",
                "Levei o Lucas para almoçar lá e foi tranquilo! Pediram mesa reservada antes, "
                "cardápio com fotos, atendimento super paciente. Não tem música alta. Aprovado!",
                noise_r=2, light_r=2, move_r=2, staff_r=4),
            make_review(joao, fisio_profile, 5, "Carlos é excepcional",
                "Trabalho com ele há 6 meses na integração sensorial. Conhecimento técnico impressionante "
                "e empatia genuína. Ele atende em casa quando preciso, manda o plano antes, e o consultório "
                "não tem nenhum cheiro. Mudou muito a minha qualidade de vida.",
                noise_r=1, light_r=2, move_r=1, staff_r=5),
        ]
        db.session.add_all(reviews)

        # ── Notificações demo ────────────────────────────────────────────────
        notifs = [
            Notification(user_id=maria.id,  title="Bem-vinda ao ConnecTEA!",
                body="Seu cadastro foi realizado com sucesso. Complete seu perfil sensorial para encontrar os melhores locais."),
            Notification(user_id=joao.id,   title="Bem-vindo ao ConnecTEA!",
                body="Seu cadastro foi realizado com sucesso. Complete seu perfil sensorial para buscas personalizadas."),
            Notification(user_id=ana.id,    title="Perfil verificado ✓",
                body="Sua formação foi verificada e você recebeu o Selo TEA ConnecTEA. Parabéns!"),
            Notification(user_id=fisio_user.id, title="Perfil verificado ✓",
                body="Sua especialização em integração sensorial foi verificada. Você agora tem o Selo TEA ConnecTEA."),
        ]
        db.session.add_all(notifs)
        db.session.commit()

        print("Banco populado com sucesso!")
        print(f"   Usuarios: {User.query.count()}")
        print(f"   Perfis:   {Profile.query.count()}")
        print(f"   Reviews:  {Review.query.count()}")


if __name__ == "__main__":
    seed()
