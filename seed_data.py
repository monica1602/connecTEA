"""
ConnecTEA — Dados iniciais
Execute: python seed_data.py
"""

from app import app, db
from models import (
    User, SensoryNeed, SensoryProfile, Specialty,
    SensoryFeature, Profile, Review, Notification
)
from werkzeug.security import generate_password_hash
from datetime import datetime
import hashlib


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ── Necessidades sensoriais ─────────────────────────────────────────
        needs_data = [
            ("auditory",      "Sensibilidade a ruídos altos",          "ear"),
            ("auditory",      "Sensibilidade a sons inesperados",       "bell-slash"),
            ("visual",        "Sensibilidade a luzes fortes",           "sun"),
            ("visual",        "Sensibilidade a estímulos visuais",      "eye-slash"),
            ("tactile",       "Sensibilidade ao toque",                 "hand"),
            ("tactile",       "Sensibilidade a texturas",               "grip"),
            ("olfactory",     "Sensibilidade a odores",                 "wind"),
            ("movement",      "Necessidade de movimento constante",     "activity"),
            ("communication", "Comunicação alternativa / aumentativa",  "message-circle"),
            ("communication", "Preferência por rotina previsível",      "calendar"),
        ]
        needs = [SensoryNeed(category=c, label=l, icon=i) for c, l, i in needs_data]
        db.session.add_all(needs)

        # ── Características sensoriais ──────────────────────────────────────
        feats_data = [
            ("noise",    "Ambiente silencioso",              "volume-x"),
            ("noise",    "Música ambiente suave",             "music"),
            ("noise",    "Horário reservado silencioso",      "clock"),
            ("light",    "Iluminação suave",                  "sun"),
            ("light",    "Cortinas para controle de luz",     "layout"),
            ("movement", "Ambiente calmo e pouco movimentado","shield"),
            ("movement", "Sala de espera tranquila",          "sofa"),
            ("routine",  "Rotina estruturada e previsível",   "list"),
            ("routine",  "Agenda antecipada enviada",         "send"),
            ("other",    "Equipe treinada em TEA",            "users"),
            ("other",    "Comunicação alternativa disponível","message-square"),
            ("other",    "Espaço sensorial / sala calma",     "home"),
            ("other",    "Atendimento domiciliar disponível", "map-pin"),
            ("other",    "Sem perfume / ambiente neutro",     "wind"),
            ("other",    "Cardápio visual / pictogramas",     "image"),
            ("other",    "Profissional bilíngue (Libras)",    "hand"),
        ]
        features = [SensoryFeature(category=c, label=l, icon=i) for c, l, i in feats_data]
        db.session.add_all(features)

        # ── Especialidades ──────────────────────────────────────────────────
        specs_data = [
            ("Psicologia",                   "brain"),
            ("Fonoaudiologia",                "mic"),
            ("Terapia Ocupacional",           "tool"),
            ("Fisioterapia",                  "activity"),
            ("Neurologia",                    "zap"),
            ("Nutrição",                      "heart"),
            ("Odontologia",                   "smile"),
            ("ABA / Análise do Comportamento","bar-chart"),
            ("Educação Especial",             "book-open"),
            ("Salão de Beleza",               "scissors"),
            ("Restaurante",                   "coffee"),
            ("Academia / Atividade Física",   "dumbbell"),
            ("Escola / Centro Educacional",   "book"),
            ("Clínica Multidisciplinar",      "plus-circle"),
            ("Espaço de Lazer",               "star"),
        ]
        specialties = [Specialty(name=n, icon=i) for n, i in specs_data]
        db.session.add_all(specialties)
        db.session.commit()

        # ── Atalhos de lookup ───────────────────────────────────────────────
        f = {feat.label: feat for feat in features}
        s = {spec.name:  spec for spec in specialties}

        # ── Usuários ────────────────────────────────────────────────────────
        def user(name, email, role, city, state, bio=""):
            return User(
                name=name, email=email,
                password_hash=generate_password_hash("senha123"),
                role=role, city=city, state=state, bio=bio,
            )

        admin = User(
            name="Admin ConnecTEA", email="admin@connectea.com.br",
            password_hash=generate_password_hash("admin123"),
            role="admin", city="São Paulo", state="SP",
        )

        # Usuários da comunidade
        maria  = user("Maria Oliveira",    "maria@email.com",  "family",  "São Paulo",       "SP", "Mãe do Lucas, 8 anos, TEA nível 2.")
        joao   = user("João Pedro Silva",  "joao@email.com",   "tea",     "Campinas",        "SP", "Tenho TEA e sou desenvolvedor.")
        lucas  = user("Lucas Ferreira",    "lucas@email.com",  "family",  "Belo Horizonte",  "MG", "Pai da Isabela, 6 anos, TEA nível 1.")
        carla  = user("Carla Mendes",      "carla@email.com",  "tea",     "Rio de Janeiro",  "RJ", "Autista adulta, advogada.")
        pedro  = user("Pedro Alves",       "pedro@email.com",  "family",  "Porto Alegre",    "RS", "Avô do Gabriel, 10 anos, TEA nível 2.")

        # Profissionais
        ana        = user("Ana Paula Souza",      "ana@email.com",        "professional", "São Paulo",      "SP")
        carlos     = user("Carlos Mendes",        "carlos@email.com",     "professional", "São Paulo",      "SP")
        beatriz    = user("Beatriz Lima",         "beatriz@email.com",    "professional", "Rio de Janeiro", "RJ")
        fernanda   = user("Fernanda Costa",       "fernanda@email.com",   "professional", "Belo Horizonte", "MG")
        rodrigo    = user("Rodrigo Santos",       "rodrigo@email.com",    "professional", "Curitiba",       "PR")
        patricia   = user("Patricia Rocha",       "patricia@email.com",   "professional", "Fortaleza",      "CE")
        guilherme  = user("Guilherme Nunes",      "guilherme@email.com",  "professional", "Brasília",       "DF")
        camila     = user("Camila Pereira",       "camila@email.com",     "professional", "Salvador",       "BA")
        thiago     = user("Thiago Oliveira",      "thiago@email.com",     "professional", "Recife",         "PE")
        marina     = user("Marina Azevedo",       "marina@email.com",     "professional", "Manaus",         "AM")

        # Estabelecimentos
        clinica_u  = user("Clínica Inclusão",             "clinica@inclusao.com.br",     "establishment", "São Paulo",      "SP")
        salao_u    = user("Salão Aconchego",              "salao@aconchego.com.br",       "establishment", "São Paulo",      "SP")
        rest_u     = user("Restaurante Sabor e Calma",    "contato@saborcalma.com.br",    "establishment", "São Paulo",      "SP")
        escola_u   = user("Escola Mundo Plural",          "contato@mundoplural.edu.br",   "establishment", "Campinas",       "SP")
        academia_u = user("Academia Movimento Livre",     "academia@movlivre.com.br",     "establishment", "Rio de Janeiro", "RJ")
        clinica2_u = user("Instituto TEA Minas",          "contato@teaminas.com.br",      "establishment", "Belo Horizonte", "MG")
        salao2_u   = user("Studio Calma Beleza",          "studio@calmabieza.com.br",     "establishment", "Curitiba",       "PR")
        rest2_u    = user("Café Tranquilo",               "cafe@tranquilo.com.br",        "establishment", "Porto Alegre",   "RS")
        odonto_u   = user("Odonto Inclusiva",             "contato@odontoinc.com.br",     "establishment", "Fortaleza",      "CE")
        lazer_u    = user("Espaço Ser",                   "contato@espacoser.com.br",     "establishment", "Brasília",       "DF")

        all_users = [admin, maria, joao, lucas, carla, pedro,
                     ana, carlos, beatriz, fernanda, rodrigo, patricia, guilherme, camila, thiago, marina,
                     clinica_u, salao_u, rest_u, escola_u, academia_u,
                     clinica2_u, salao2_u, rest2_u, odonto_u, lazer_u]
        db.session.add_all(all_users)
        db.session.commit()

        # ── Perfis sensoriais ───────────────────────────────────────────────
        db.session.add(SensoryProfile(
            user_id=maria.id, auditory_sensitivity=5, visual_sensitivity=3,
            tactile_sensitivity=4, olfactory_sensitivity=3, movement_sensitivity=2,
            communication_notes="Lucas usa comunicação verbal com suporte de pictogramas.",
            notes="O Lucas reage muito a ruídos altos e inesperados.",
        ))
        db.session.add(SensoryProfile(
            user_id=joao.id, auditory_sensitivity=4, visual_sensitivity=4,
            tactile_sensitivity=3, olfactory_sensitivity=5, movement_sensitivity=2,
            communication_notes="Comunicação verbal fluente. Prefiro e-mail a telefone.",
            notes="Muito sensível a odores fortes. Fluorescentes me cansam.",
        ))
        db.session.add(SensoryProfile(
            user_id=carla.id, auditory_sensitivity=3, visual_sensitivity=5,
            tactile_sensitivity=4, olfactory_sensitivity=4, movement_sensitivity=3,
            notes="Hipersensibilidade visual intensa. Ambientes com muitos estímulos me sobrecarregam.",
        ))
        db.session.commit()

        # ── Perfis públicos ──────────────────────────────────────────────────
        profiles_data = []

        # 1. Psicóloga Ana — SP
        p1 = Profile(
            user_id=ana.id, profile_type="professional",
            display_name="Dra. Ana Paula Souza — Psicóloga TEA",
            description="Psicóloga com pós-graduação em neuropsicologia e especialização em TEA. "
                        "Atendimento individual para crianças, adolescentes e adultos. "
                        "Comunicação aumentativa disponível, sem odores, iluminação regulável.",
            address="Rua Augusta, 1200 — Consolação", city="São Paulo", state="SP", zip_code="01305-100",
            phone="(11) 99999-0001", whatsapp="11999990001",
            noise_level=1, light_level=2, movement_level=1,
            routine_notes="Agenda enviada com antecedência. Sala preparada antes da chegada.",
            sensory_notes="Sala sem odores, brinquedos sensoriais, luz regulável.",
            tea_verified=True, verified_at=datetime(2025, 3, 10), accepts_booking=True,
        )
        p1._specs = [s["Psicologia"]]
        p1._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Rotina estruturada e previsível"],
                     f["Agenda antecipada enviada"], f["Equipe treinada em TEA"], f["Sem perfume / ambiente neutro"]]

        # 2. Fisioterapeuta Carlos — SP
        p2 = Profile(
            user_id=carlos.id, profile_type="professional",
            display_name="Carlos Mendes — Fisioterapeuta Integração Sensorial",
            description="Fisioterapeuta especializado em integração sensorial e TEA. "
                        "Trabalho com regulação sensorial, integração vestibular e proprioceptiva. "
                        "Atendimento domiciliar disponível.",
            address="Rua Vergueiro, 3200 — Vila Mariana", city="São Paulo", state="SP", zip_code="04101-300",
            phone="(11) 96666-4444", whatsapp="11966664444",
            noise_level=1, light_level=2, movement_level=1,
            routine_notes="Rotina de atendimento enviada por escrito antes da sessão.",
            sensory_notes="Equipamentos sensoriais (balança, rolo, plataforma vibratória).",
            tea_verified=True, verified_at=datetime(2025, 6, 20), accepts_booking=True,
        )
        p2._specs = [s["Fisioterapia"], s["Terapia Ocupacional"]]
        p2._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Rotina estruturada e previsível"],
                     f["Agenda antecipada enviada"], f["Equipe treinada em TEA"],
                     f["Atendimento domiciliar disponível"], f["Sem perfume / ambiente neutro"]]

        # 3. Fonoaudióloga Beatriz — RJ
        p3 = Profile(
            user_id=beatriz.id, profile_type="professional",
            display_name="Dra. Beatriz Lima — Fonoaudióloga CAA",
            description="Fonoaudióloga especializada em comunicação aumentativa e alternativa para pessoas com TEA. "
                        "Uso de PECS, Proloquo2Go e pranchas de comunicação. "
                        "Atendimento presencial no Rio de Janeiro e online.",
            address="Av. Nossa Sra. de Copacabana, 680", city="Rio de Janeiro", state="RJ", zip_code="22050-001",
            phone="(21) 98877-6655", whatsapp="21988776655",
            noise_level=1, light_level=2, movement_level=1,
            routine_notes="Sessões sempre no mesmo formato para garantir previsibilidade.",
            sensory_notes="Sala com isolamento acústico, sem odores, luz difusa.",
            tea_verified=True, verified_at=datetime(2025, 4, 5), accepts_booking=True,
        )
        p3._specs = [s["Fonoaudiologia"]]
        p3._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Rotina estruturada e previsível"],
                     f["Comunicação alternativa disponível"], f["Equipe treinada em TEA"], f["Sem perfume / ambiente neutro"]]

        # 4. Terapeuta Ocupacional Fernanda — BH
        p4 = Profile(
            user_id=fernanda.id, profile_type="professional",
            display_name="Fernanda Costa — Terapeuta Ocupacional",
            description="Terapeuta Ocupacional com 12 anos de experiência em TEA. "
                        "Especialista em integração sensorial e atividades da vida diária. "
                        "Trabalha com crianças e adultos. Sala sensorial equipada.",
            address="Av. do Contorno, 4520 — Funcionários", city="Belo Horizonte", state="MG", zip_code="30110-916",
            phone="(31) 97755-3344", whatsapp="31977553344",
            noise_level=1, light_level=1, movement_level=1,
            routine_notes="Protocolo sensorial personalizado para cada paciente.",
            sensory_notes="Sala sensorial com balanço, piscina de bolas, luzes LED reguláveis.",
            tea_verified=True, verified_at=datetime(2025, 2, 18), accepts_booking=True,
        )
        p4._specs = [s["Terapia Ocupacional"]]
        p4._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Sala de espera tranquila"],
                     f["Espaço sensorial / sala calma"], f["Rotina estruturada e previsível"],
                     f["Equipe treinada em TEA"], f["Sem perfume / ambiente neutro"]]

        # 5. Analista ABA Rodrigo — Curitiba
        p5 = Profile(
            user_id=rodrigo.id, profile_type="professional",
            display_name="Rodrigo Santos — Analista do Comportamento (BCBA)",
            description="Analista do comportamento certificado (BCBA) com foco em ABA para TEA. "
                        "Programas de habilidades sociais, comunicação funcional e redução de comportamentos desafiadores. "
                        "Atendimento clínico e escolar.",
            address="Rua XV de Novembro, 890 — Centro", city="Curitiba", state="PR", zip_code="80020-310",
            phone="(41) 99644-2211", whatsapp="41996442211",
            noise_level=2, light_level=2, movement_level=1,
            routine_notes="Cada sessão segue um plano pré-definido com os cuidadores.",
            sensory_notes="Ambiente organizado, sem distrações visuais excessivas.",
            tea_verified=True, verified_at=datetime(2025, 5, 12), accepts_booking=True,
        )
        p5._specs = [s["ABA / Análise do Comportamento"]]
        p5._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Rotina estruturada e previsível"],
                     f["Agenda antecipada enviada"], f["Equipe treinada em TEA"]]

        # 6. Neurologista Patricia — Fortaleza
        p6 = Profile(
            user_id=patricia.id, profile_type="professional",
            display_name="Dra. Patricia Rocha — Neuropediatra TEA",
            description="Neuropediatra com pós-graduação em transtornos do neurodesenvolvimento. "
                        "Diagnóstico e acompanhamento de TEA em crianças e adolescentes. "
                        "Consultas com tempo estendido e ambiente adaptado.",
            address="Av. Santos Dumont, 5335 — Aldeota", city="Fortaleza", state="CE", zip_code="60150-161",
            phone="(85) 98833-1100", whatsapp="85988331100",
            noise_level=2, light_level=2, movement_level=2,
            routine_notes="Consulta previamente explicada por escrito à família.",
            sensory_notes="Sala de espera separada para pacientes com TEA.",
            tea_verified=True, verified_at=datetime(2025, 7, 3), accepts_booking=True,
        )
        p6._specs = [s["Neurologia"]]
        p6._feats = [f["Sala de espera tranquila"], f["Ambiente silencioso"], f["Rotina estruturada e previsível"],
                     f["Agenda antecipada enviada"], f["Equipe treinada em TEA"]]

        # 7. Psicólogo Guilherme — Brasília
        p7 = Profile(
            user_id=guilherme.id, profile_type="professional",
            display_name="Guilherme Nunes — Psicólogo Adultos TEA",
            description="Psicólogo especializado no atendimento de adultos com TEA. "
                        "Foco em autoconhecimento, relações sociais, carreira e saúde mental. "
                        "Atendimento presencial em Brasília e online para todo o Brasil.",
            address="SGAS 915, Bloco G — Asa Sul", city="Brasília", state="DF", zip_code="70390-150",
            phone="(61) 99911-8800", whatsapp="61999118800",
            noise_level=1, light_level=2, movement_level=1,
            routine_notes="Roteiro da sessão enviado por e-mail antes do atendimento.",
            sensory_notes="Consultório silencioso, sem perfume, luz quente e regulável.",
            tea_verified=True, verified_at=datetime(2025, 8, 1), accepts_booking=True,
        )
        p7._specs = [s["Psicologia"]]
        p7._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Sem perfume / ambiente neutro"],
                     f["Rotina estruturada e previsível"], f["Agenda antecipada enviada"],
                     f["Equipe treinada em TEA"], f["Atendimento domiciliar disponível"]]

        # 8. Fonoaudióloga Camila — Salvador
        p8 = Profile(
            user_id=camila.id, profile_type="professional",
            display_name="Camila Pereira — Fonoaudióloga e Musicoterapeuta",
            description="Fonoaudióloga com formação complementar em musicoterapia aplicada ao TEA. "
                        "Usa música e ritmo como recurso terapêutico para linguagem e comunicação. "
                        "Atendimento para crianças de 2 a 12 anos.",
            address="Av. Tancredo Neves, 1632 — Caminho das Árvores", city="Salvador", state="BA", zip_code="41820-021",
            phone="(71) 98822-5566", whatsapp="71988225566",
            noise_level=2, light_level=2, movement_level=2,
            routine_notes="Sessões musicais com repertório familiar ao paciente.",
            sensory_notes="Instrumentos suaves. Sem odores. Luz aquecida.",
            tea_verified=False, accepts_booking=True,
        )
        p8._specs = [s["Fonoaudiologia"]]
        p8._feats = [f["Iluminação suave"], f["Rotina estruturada e previsível"],
                     f["Equipe treinada em TEA"], f["Sem perfume / ambiente neutro"]]

        # 9. Psicopedagogo Thiago — Recife
        p9 = Profile(
            user_id=thiago.id, profile_type="professional",
            display_name="Thiago Oliveira — Psicopedagogo TEA",
            description="Psicopedagogo especializado em aprendizagem e TEA. "
                        "Avaliação e intervenção em dificuldades escolares, alfabetização e matemática. "
                        "Parceria com escolas regulares para inclusão.",
            address="Av. Boa Viagem, 3400 — Boa Viagem", city="Recife", state="PE", zip_code="51020-001",
            phone="(81) 99733-4422", whatsapp="81997334422",
            noise_level=1, light_level=2, movement_level=1,
            routine_notes="Sessões com materiais preparados e agenda visual.",
            sensory_notes="Sala silenciosa, organizada, sem estímulos excessivos.",
            tea_verified=False, accepts_booking=True,
        )
        p9._specs = [s["Educação Especial"]]
        p9._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Rotina estruturada e previsível"],
                     f["Comunicação alternativa disponível"], f["Equipe treinada em TEA"]]

        # 10. Nutricionista Marina — Manaus
        p10 = Profile(
            user_id=marina.id, profile_type="professional",
            display_name="Marina Azevedo — Nutricionista Comportamental TEA",
            description="Nutricionista especializada em seletividade alimentar e TEA. "
                        "Intervenção nutricional respeitosa, sem julgamentos, com foco em ampliar repertório alimentar. "
                        "Atendimento online disponível.",
            address="Av. Djalma Batista, 1661 — Chapada", city="Manaus", state="AM", zip_code="69050-010",
            phone="(92) 99655-7788", whatsapp="92996557788",
            noise_level=2, light_level=2, movement_level=1,
            routine_notes="Consulta com protocolo de seletividade enviado antes.",
            sensory_notes="Consultas presenciais em ambiente calmo, atendimento online disponível.",
            tea_verified=False, accepts_booking=True,
        )
        p10._specs = [s["Nutrição"]]
        p10._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Equipe treinada em TEA"],
                      f["Rotina estruturada e previsível"], f["Atendimento domiciliar disponível"]]

        # 11. Clínica Inclusão — SP (estabelecimento)
        p11 = Profile(
            user_id=clinica_u.id, profile_type="establishment",
            display_name="Clínica Inclusão — Multidisciplinar TEA",
            description="Clínica multidisciplinar especializada em TEA e neurodesenvolvimento. "
                        "Equipe com psicólogos, fonoaudiólogos, terapeutas ocupacionais e ABA. "
                        "Sala de integração sensorial, sala calma e recepção adaptada.",
            address="Av. Paulista, 900 — Bela Vista", city="São Paulo", state="SP", zip_code="01310-100",
            phone="(11) 3333-4444", whatsapp="11933334444", website="https://clinicainclusao.com.br",
            noise_level=1, light_level=2, movement_level=2,
            routine_notes="Painéis de rotina visual na recepção. Confirmação antecipada por mensagem.",
            sensory_notes="Sala sensorial completa. Equipe toda treinada.",
            tea_verified=True, verified_at=datetime(2025, 1, 15), accepts_booking=True,
        )
        p11._specs = [s["Psicologia"], s["Fonoaudiologia"], s["Terapia Ocupacional"], s["Clínica Multidisciplinar"]]
        p11._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Sala de espera tranquila"],
                      f["Rotina estruturada e previsível"], f["Equipe treinada em TEA"],
                      f["Comunicação alternativa disponível"], f["Espaço sensorial / sala calma"],
                      f["Sem perfume / ambiente neutro"]]

        # 12. Salão Aconchego — SP (estabelecimento)
        p12 = Profile(
            user_id=salao_u.id, profile_type="establishment",
            display_name="Salão Aconchego — Corte Inclusivo",
            description="Salão de beleza com horários exclusivos para pessoas com TEA. "
                        "Sem música alta, profissionais treinados para adaptar o serviço. "
                        "Visita prévia de ambientação disponível.",
            address="Rua dos Pinheiros, 450 — Pinheiros", city="São Paulo", state="SP", zip_code="05422-010",
            phone="(11) 98888-7777", whatsapp="11988887777",
            noise_level=2, light_level=2, movement_level=2,
            routine_notes="Procedimento explicado passo a passo antes e durante.",
            sensory_notes="Tesouras silenciosas, cadeira adaptada, sem espelhos diretos se necessário.",
            tea_verified=False, accepts_booking=True,
        )
        p12._specs = [s["Salão de Beleza"]]
        p12._feats = [f["Horário reservado silencioso"], f["Iluminação suave"],
                      f["Ambiente calmo e pouco movimentado"], f["Equipe treinada em TEA"],
                      f["Sem perfume / ambiente neutro"], f["Agenda antecipada enviada"]]

        # 13. Restaurante Sabor e Calma — SP (estabelecimento)
        p13 = Profile(
            user_id=rest_u.id, profile_type="establishment",
            display_name="Sabor e Calma — Restaurante Acessível",
            description="Restaurante familiar com ambiente tranquilo e cardápio visual com fotos. "
                        "Mesa reservada em área silenciosa. Sem música alta. "
                        "Equipe com treinamento inclusivo.",
            address="Rua Oscar Freire, 200 — Jardins", city="São Paulo", state="SP", zip_code="01426-001",
            phone="(11) 97777-5555", whatsapp="11977775555",
            noise_level=2, light_level=2, movement_level=2,
            routine_notes="Cardápio visual disponível. Mesas reservadas para necessidades especiais.",
            sensory_notes="Sem música alta. Iluminação aquecida. Entrada sem degraus.",
            tea_verified=False, accepts_booking=True,
        )
        p13._specs = [s["Restaurante"]]
        p13._feats = [f["Música ambiente suave"], f["Iluminação suave"],
                      f["Ambiente calmo e pouco movimentado"], f["Equipe treinada em TEA"],
                      f["Cardápio visual / pictogramas"], f["Rotina estruturada e previsível"]]

        # 14. Escola Mundo Plural — Campinas (estabelecimento)
        p14 = Profile(
            user_id=escola_u.id, profile_type="establishment",
            display_name="Escola Mundo Plural — Educação Inclusiva",
            description="Escola de ensino fundamental com proposta inclusiva para alunos com TEA. "
                        "Salas com no máximo 15 alunos, profissionais de apoio especializados, "
                        "sala de recursos e rotinas visuais em todas as turmas.",
            address="Rua Dr. Quirino, 1890 — Centro", city="Campinas", state="SP", zip_code="13015-091",
            phone="(19) 3232-5566", whatsapp="19993325566", website="https://mundoplural.edu.br",
            noise_level=2, light_level=2, movement_level=3,
            routine_notes="Agenda visual diária para cada aluno. Transição entre atividades sinalizada.",
            sensory_notes="Sala de recursos com equipamentos sensoriais. Pátio com área quieta.",
            tea_verified=True, verified_at=datetime(2025, 3, 22), accepts_booking=False,
        )
        p14._specs = [s["Escola / Centro Educacional"], s["Educação Especial"]]
        p14._feats = [f["Iluminação suave"], f["Sala de espera tranquila"], f["Rotina estruturada e previsível"],
                      f["Comunicação alternativa disponível"], f["Equipe treinada em TEA"],
                      f["Espaço sensorial / sala calma"]]

        # 15. Academia Movimento Livre — RJ (estabelecimento)
        p15 = Profile(
            user_id=academia_u.id, profile_type="establishment",
            display_name="Academia Movimento Livre — Atividade Física Inclusiva",
            description="Academia especializada em atividade física para pessoas com TEA e outras condições. "
                        "Instrutores treinados, turmas reduzidas, horários exclusivos. "
                        "Natação adaptada, musculação supervisionada e dança inclusiva.",
            address="Rua Voluntários da Pátria, 190 — Botafogo", city="Rio de Janeiro", state="RJ", zip_code="22270-010",
            phone="(21) 99944-3322", whatsapp="21999443322",
            noise_level=3, light_level=2, movement_level=3,
            routine_notes="Aula sempre no mesmo formato. Mudanças comunicadas com antecedência.",
            sensory_notes="Turmas pequenas. Música em volume reduzido. Sem odores fortes.",
            tea_verified=False, accepts_booking=True,
        )
        p15._specs = [s["Academia / Atividade Física"]]
        p15._feats = [f["Iluminação suave"], f["Horário reservado silencioso"],
                      f["Rotina estruturada e previsível"], f["Equipe treinada em TEA"]]

        # 16. Instituto TEA Minas — BH (estabelecimento)
        p16 = Profile(
            user_id=clinica2_u.id, profile_type="establishment",
            display_name="Instituto TEA Minas — Centro de Referência",
            description="Centro de referência em diagnóstico e intervenção para TEA em Minas Gerais. "
                        "Equipe multiprofissional, avaliação neuropsicológica completa, grupos terapêuticos "
                        "e orientação para famílias.",
            address="Rua Paraíba, 550 — Funcionários", city="Belo Horizonte", state="MG", zip_code="30130-140",
            phone="(31) 3282-9900", whatsapp="31998829900", website="https://teaminas.com.br",
            noise_level=1, light_level=1, movement_level=1,
            routine_notes="Protocolos claros para cada tipo de atendimento, enviados com antecedência.",
            sensory_notes="Todas as salas com isolamento acústico. Iluminação regulável. Zero perfume.",
            tea_verified=True, verified_at=datetime(2025, 2, 10), accepts_booking=True,
        )
        p16._specs = [s["Clínica Multidisciplinar"], s["Psicologia"], s["Fonoaudiologia"], s["ABA / Análise do Comportamento"]]
        p16._feats = [f["Ambiente silencioso"], f["Iluminação suave"], f["Sala de espera tranquila"],
                      f["Rotina estruturada e previsível"], f["Agenda antecipada enviada"],
                      f["Equipe treinada em TEA"], f["Comunicação alternativa disponível"],
                      f["Espaço sensorial / sala calma"], f["Sem perfume / ambiente neutro"]]

        # 17. Studio Calma Beleza — Curitiba (estabelecimento)
        p17 = Profile(
            user_id=salao2_u.id, profile_type="establishment",
            display_name="Studio Calma Beleza — Curitiba",
            description="Estúdio de beleza com atendimento adaptado para pessoas com TEA, TDAH e outras condições. "
                        "Atendimento individual sem outros clientes, sem ruídos, com toda a sequência explicada antecipadamente. "
                        "Corte, coloração e hidratação.",
            address="Rua Comendador Araújo, 340 — Centro", city="Curitiba", state="PR", zip_code="80420-000",
            phone="(41) 99822-1133", whatsapp="41998221133",
            noise_level=1, light_level=2, movement_level=1,
            routine_notes="Sequência de serviço enviada por mensagem antes do agendamento.",
            sensory_notes="Produtos sem perfume disponíveis. Atendimento individual.",
            tea_verified=True, verified_at=datetime(2025, 9, 5), accepts_booking=True,
        )
        p17._specs = [s["Salão de Beleza"]]
        p17._feats = [f["Horário reservado silencioso"], f["Iluminação suave"],
                      f["Ambiente calmo e pouco movimentado"], f["Agenda antecipada enviada"],
                      f["Equipe treinada em TEA"], f["Sem perfume / ambiente neutro"]]

        # 18. Café Tranquilo — Porto Alegre (estabelecimento)
        p18 = Profile(
            user_id=rest2_u.id, profile_type="establishment",
            display_name="Café Tranquilo — Porto Alegre",
            description="Cafeteria acolhedora com ambiente calmo, iluminação quente e música muito suave. "
                        "Cardápio com fotos e descrições claras. "
                        "Reservas especiais com mesa isolada disponíveis para famílias que precisam.",
            address="Rua Padre Chagas, 120 — Moinhos de Vento", city="Porto Alegre", state="RS", zip_code="90570-080",
            phone="(51) 98711-2244", whatsapp="51987112244",
            noise_level=2, light_level=1, movement_level=1,
            routine_notes="Cardápio visual impresso e digital.",
            sensory_notes="Sem música alta. Luz aquecida e regulável. Canto reservado disponível.",
            tea_verified=False, accepts_booking=True,
        )
        p18._specs = [s["Restaurante"]]
        p18._feats = [f["Música ambiente suave"], f["Iluminação suave"],
                      f["Ambiente calmo e pouco movimentado"], f["Cardápio visual / pictogramas"],
                      f["Equipe treinada em TEA"], f["Sem perfume / ambiente neutro"]]

        # 19. Odonto Inclusiva — Fortaleza (estabelecimento)
        p19 = Profile(
            user_id=odonto_u.id, profile_type="establishment",
            display_name="Odonto Inclusiva — Dentista para TEA",
            description="Clínica odontológica especializada no atendimento de pacientes com TEA e fobia dentária. "
                        "Técnica de dessensibilização gradual, sedação consciente se necessário, "
                        "ambiente adaptado e equipe treinada.",
            address="Av. Washington Soares, 3000 — Edson Queiroz", city="Fortaleza", state="CE", zip_code="60811-905",
            phone="(85) 99755-8844", whatsapp="85997558844",
            noise_level=2, light_level=2, movement_level=1,
            routine_notes="Visita de familiarização antes do primeiro procedimento.",
            sensory_notes="Equipamentos explicados antes de usar. Óculos de sol disponível. Sem perfume.",
            tea_verified=True, verified_at=datetime(2025, 6, 14), accepts_booking=True,
        )
        p19._specs = [s["Odontologia"]]
        p19._feats = [f["Iluminação suave"], f["Rotina estruturada e previsível"],
                      f["Agenda antecipada enviada"], f["Equipe treinada em TEA"],
                      f["Sem perfume / ambiente neutro"], f["Sala de espera tranquila"]]

        # 20. Espaço Ser — Brasília (estabelecimento)
        p20 = Profile(
            user_id=lazer_u.id, profile_type="establishment",
            display_name="Espaço Ser — Lazer e Convivência Inclusiva",
            description="Espaço de lazer e convivência para pessoas com TEA e suas famílias. "
                        "Brinquedoteca sensorial, ateliê de artes, sardinhas musicais adaptadas e grupos de convivência. "
                        "Ambiente controlado com baixo estímulo sensorial.",
            address="SQN 302, Bloco H — Asa Norte", city="Brasília", state="DF", zip_code="70736-080",
            phone="(61) 99533-7766", whatsapp="61995337766", website="https://espacoser.com.br",
            noise_level=2, light_level=2, movement_level=2,
            routine_notes="Programação semanal fixa enviada para as famílias toda sexta-feira.",
            sensory_notes="Sala sensorial, brinquedoteca adaptada, área de descompressão.",
            tea_verified=False, accepts_booking=True,
        )
        p20._specs = [s["Espaço de Lazer"]]
        p20._feats = [f["Iluminação suave"], f["Sala de espera tranquila"], f["Rotina estruturada e previsível"],
                      f["Espaço sensorial / sala calma"], f["Equipe treinada em TEA"],
                      f["Comunicação alternativa disponível"]]

        all_profiles = [p1,p2,p3,p4,p5,p6,p7,p8,p9,p10,
                        p11,p12,p13,p14,p15,p16,p17,p18,p19,p20]
        db.session.add_all(all_profiles)
        db.session.flush()  # garante IDs antes de configurar M2M

        for p in all_profiles:
            p.specialties      = p._specs
            p.sensory_features = p._feats

        db.session.commit()

        # ── Avaliações ───────────────────────────────────────────────────────
        def review(author, profile, rating, title, body,
                   noise_r=None, light_r=None, move_r=None, staff_r=None, status="approved"):
            now = datetime.utcnow()
            h   = hashlib.sha256(f"{author.id}|{profile.id}|{body}|{now.isoformat()}".encode()).hexdigest()
            return Review(
                profile_id=profile.id, author_id=author.id,
                rating=rating, title=title, body=body,
                noise_rating=noise_r, light_rating=light_r,
                movement_rating=move_r, staff_rating=staff_r,
                reviewer_role=author.role, content_hash=h, status=status,
            )

        reviews = [
            # Psicóloga Ana
            review(maria, p1, 5, "Transformou a vida do meu filho",
                "A Dra. Ana é incrível. Sala silenciosa, sem cheiro, agenda por escrito. "
                "O Lucas finalmente consegue ficar tranquilo durante as sessões.",
                noise_r=1, light_r=2, move_r=1, staff_r=5),
            review(joao, p1, 5, "Finalmente uma psicóloga que me entende",
                "Ela nunca usa perfume, a luz é regulável e me dá a estrutura que preciso. "
                "Depois de anos tentando em lugares barulhentos, encontrei ela.",
                noise_r=1, light_r=1, move_r=1, staff_r=5),
            review(carla, p1, 4, "Excelente atendimento para adultos autistas",
                "Raro encontrar psicóloga que saiba atender adultos com TEA. "
                "Ambiente impecável, muito respeitosa.",
                noise_r=1, light_r=2, move_r=1, staff_r=4),

            # Fisioterapeuta Carlos
            review(joao, p2, 5, "Carlos é excepcional",
                "6 meses de integração sensorial com ele. Conhecimento técnico impressionante "
                "e empatia genuína. Muda muito a qualidade de vida.",
                noise_r=1, light_r=2, move_r=1, staff_r=5),
            review(pedro, p2, 5, "Indicado pelo neurologista do meu neto",
                "O Gabriel adora as sessões. Carlos explica tudo antes e o ambiente é perfeito.",
                noise_r=1, light_r=2, move_r=1, staff_r=5),

            # Fonoaudióloga Beatriz — RJ
            review(lucas, p3, 5, "Melhor fonoaudióloga do Rio",
                "A Beatriz usa CAA de forma impressionante. A Isabela começou a se comunicar melhor "
                "em apenas 3 meses. Ela manda o plano de cada sessão antes.",
                noise_r=1, light_r=2, move_r=1, staff_r=5),
            review(carla, p3, 4, "Abordagem muito respeitosa",
                "Ela realmente entende que comunicação tem múltiplas formas. "
                "Ambiente silencioso e sem odores.",
                noise_r=1, light_r=2, move_r=1, staff_r=4),

            # Terapeuta Fernanda — BH
            review(lucas, p4, 5, "Sala sensorial incrível",
                "A sala sensorial dela é equipadíssima. A Isabela chegou com resistência "
                "e em 10 minutos estava adorando a sessão.",
                noise_r=1, light_r=1, move_r=1, staff_r=5),

            # ABA Rodrigo — Curitiba
            review(pedro, p5, 5, "Resultados visíveis em 2 meses",
                "O Gabriel reduziu muito os comportamentos desafiadores com o trabalho do Rodrigo. "
                "Ele é muito sério e bem qualificado.",
                noise_r=2, light_r=2, move_r=1, staff_r=5),

            # Neurologista Patricia — Fortaleza
            review(maria, p6, 4, "Consulta tranquila e bem organizada",
                "A Dra. Patrícia reserva sala de espera separada para crianças com TEA. "
                "Consultou o Lucas sem pressa e explicou tudo detalhadamente.",
                noise_r=2, light_r=2, move_r=2, staff_r=4),

            # Clínica Inclusão — SP
            review(maria, p11, 5, "Clínica referência em São Paulo",
                "A Clínica Inclusão tem tudo que precisamos. Sala sensorial incrível, equipe preparada. "
                "O Lucas foi pela primeira vez sem chorar!",
                noise_r=1, light_r=2, move_r=2, staff_r=5),
            review(joao, p11, 5, "Melhor clínica que conheço para adultos TEA",
                "Fui como adulto autista e fui tratado com muito respeito. "
                "Todos os profissionais realmente entendem TEA.",
                noise_r=1, light_r=2, move_r=2, staff_r=5),
            review(carla, p11, 4, "Ótima mas fica longe do centro",
                "Estrutura excelente, equipe maravilhosa. O único ponto é a localização.",
                noise_r=1, light_r=1, move_r=2, staff_r=5),

            # Salão Aconchego — SP
            review(joao, p12, 4, "Corte de cabelo sem trauma",
                "Finalmente consigo cortar o cabelo sem colapso. Horário exclusivo, sem música, "
                "explicam cada passo. Espelhos podem refletir muito, mas dá pra pedir pra ajustar.",
                noise_r=2, light_r=3, move_r=2, staff_r=4),
            review(maria, p12, 4, "O Lucas conseguiu cortar o cabelo!",
                "Depois de anos de luta, conseguimos. Eles foram pacientíssimos, "
                "explicaram tudo e respeitaram o tempo dele.",
                noise_r=2, light_r=2, move_r=2, staff_r=4),

            # Restaurante Sabor e Calma — SP
            review(maria, p13, 4, "Otima opcao para almoco em familia",
                "Levei o Lucas para almoçar lá e foi tranquilo! Mesa reservada, "
                "cardápio com fotos, atendimento paciente. Sem música alta. Aprovado!",
                noise_r=2, light_r=2, move_r=2, staff_r=4),
            review(carla, p13, 4, "Uma das poucas opções em SP",
                "Ambiente calmo, comida boa, atendentes treinados. Recomendo para famílias TEA.",
                noise_r=2, light_r=2, move_r=2, staff_r=4),

            # Instituto TEA Minas — BH
            review(lucas, p16, 5, "Centro de referência mesmo",
                "A Isabela foi avaliada lá. Processo sem estresse nenhum, "
                "sala adaptada, todos sabem lidar com TEA. Melhor estrutura que já vi.",
                noise_r=1, light_r=1, move_r=1, staff_r=5),

            # Studio Calma Beleza — Curitiba
            review(pedro, p17, 5, "O Gabriel cortou o cabelo pela primeira vez no salão",
                "Nunca conseguimos antes. Eles mandam a sequência antes, ficamos sozinhos, "
                "sem barulho. Foi emocionante ver o Gabriel tranquilo.",
                noise_r=1, light_r=2, move_r=1, staff_r=5),

            # Odonto Inclusiva — Fortaleza
            review(maria, p19, 5, "Dentista que realmente entende TEA",
                "O Lucas tem fobia de dentista mas conseguiu fazer uma limpeza lá. "
                "Eles fazem visita de ambientação antes e explicam cada equipamento.",
                noise_r=2, light_r=2, move_r=1, staff_r=5),

            # Espaço Ser — Brasília
            review(joao, p20, 5, "Espaço maravilhoso para adultos autistas",
                "Finalmente um lugar de lazer que pensa em nós. Grupos de convivência, "
                "brinquedoteca sensorial, programação previsível. Me sinto seguro lá.",
                noise_r=2, light_r=2, move_r=2, staff_r=5),
            review(pedro, p20, 4, "O Gabriel adora as tardes lá",
                "Levamos toda semana. A equipe conhece cada criança pelo nome e sabe das necessidades.",
                noise_r=2, light_r=2, move_r=2, staff_r=4),
        ]
        db.session.add_all(reviews)

        # ── Notificações ─────────────────────────────────────────────────────
        notifs = [
            Notification(user_id=maria.id,  title="Bem-vinda ao ConnecTEA!",
                body="Complete seu perfil sensorial para buscas personalizadas."),
            Notification(user_id=joao.id,   title="Bem-vindo ao ConnecTEA!",
                body="Complete seu perfil sensorial para buscas personalizadas."),
            Notification(user_id=ana.id,    title="Perfil verificado!",
                body="Sua formacao foi verificada. Voce tem o Selo TEA ConnecTEA!"),
            Notification(user_id=carlos.id, title="Perfil verificado!",
                body="Sua especializacao foi verificada. Voce tem o Selo TEA ConnecTEA!"),
        ]
        db.session.add_all(notifs)
        db.session.commit()

        print("Banco populado com sucesso!")
        print(f"   Usuarios:    {User.query.count()}")
        print(f"   Perfis:      {Profile.query.count()}")
        print(f"   Reviews:     {Review.query.count()}")
        print(f"   Especialidades: {Specialty.query.count()}")


if __name__ == "__main__":
    seed()
