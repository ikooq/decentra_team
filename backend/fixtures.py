"""
Database fixtures for development and testing
"""
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from .models.user import User
from .models.team import Team
from .models.team_member import TeamMember
from .models.submission import Submission, SubmissionStatus
from .models.post import Post
from .models.schedule import Event
from .models.partner import Partner
from .core.security import get_password_hash


def create_fixtures(db: Session):
    """Create sample data for development"""
    
    # Create sample users
    users = [
        User(
            email="admin@decentrathon.com",
            hashed_password=get_password_hash("admin123"),
            name="Admin User",
            handle="admin",
            is_admin=True,
            is_active=True
        ),
        User(
            email="john@example.com",
            hashed_password=get_password_hash("password123"),
            name="John Doe",
            handle="johndoe",
            city="Moscow",
            skills="JavaScript, React, Solidity",
            is_active=True
        ),
        User(
            email="jane@example.com",
            hashed_password=get_password_hash("password123"),
            name="Jane Smith",
            handle="janesmith",
            city="St. Petersburg",
            skills="Python, FastAPI, Web3",
            is_active=True
        ),
        User(
            email="alex@example.com",
            hashed_password=get_password_hash("password123"),
            name="Alex Johnson",
            handle="alexj",
            city="Kazan",
            skills="Rust, Substrate, DeFi",
            is_active=True
        )
    ]
    
    for user in users:
        existing_user = db.query(User).filter(User.email == user.email).first()
        if not existing_user:
            db.add(user)
    
    db.commit()
    
    # Get created users
    admin_user = db.query(User).filter(User.email == "admin@decentrathon.com").first()
    john_user = db.query(User).filter(User.email == "john@example.com").first()
    jane_user = db.query(User).filter(User.email == "jane@example.com").first()
    alex_user = db.query(User).filter(User.email == "alex@example.com").first()
    
    # Create sample teams
    teams = [
        Team(
            name="DeFi Masters",
            track="DeFi & DEX",
            description="Создаем революционные DeFi протоколы",
            invite_code="DEFI123",
            owner_id=john_user.id
        ),
        Team(
            name="NFT Innovators",
            track="NFT & Metaverse",
            description="Развиваем экосистему NFT и метавселенных",
            invite_code="NFT456",
            owner_id=jane_user.id
        ),
        Team(
            name="Web3 Builders",
            track="Web3 Infrastructure",
            description="Строим инфраструктуру для Web3",
            invite_code="WEB3789",
            owner_id=alex_user.id
        )
    ]
    
    for team in teams:
        existing_team = db.query(Team).filter(Team.name == team.name).first()
        if not existing_team:
            db.add(team)
    
    db.commit()
    
    # Get created teams
    defi_team = db.query(Team).filter(Team.name == "DeFi Masters").first()
    nft_team = db.query(Team).filter(Team.name == "NFT Innovators").first()
    web3_team = db.query(Team).filter(Team.name == "Web3 Builders").first()
    
    # Create team memberships
    team_members = [
        TeamMember(user_id=john_user.id, team_id=defi_team.id, role="owner"),
        TeamMember(user_id=jane_user.id, team_id=nft_team.id, role="owner"),
        TeamMember(user_id=alex_user.id, team_id=web3_team.id, role="owner"),
    ]
    
    for member in team_members:
        existing_member = db.query(TeamMember).filter(
            TeamMember.user_id == member.user_id,
            TeamMember.team_id == member.team_id
        ).first()
        if not existing_member:
            db.add(member)
    
    db.commit()
    
    # Create sample submissions
    submissions = [
        Submission(
            team_id=defi_team.id,
            title="DeFiSwap Protocol",
            summary="Децентрализованная биржа с автоматическим маркет-мейкером и низкими комиссиями",
            repo_url="https://github.com/johndoe/defiswap",
            demo_url="https://demo.defiswap.com",
            video_url="https://youtube.com/watch?v=example1",
            status=SubmissionStatus.SUBMITTED
        ),
        Submission(
            team_id=nft_team.id,
            title="MetaArt Gallery",
            summary="Виртуальная галерея для NFT искусства с VR поддержкой",
            repo_url="https://github.com/janesmith/metaart",
            demo_url="https://demo.metaart.com",
            video_url="https://youtube.com/watch?v=example2",
            status=SubmissionStatus.DRAFT
        ),
        Submission(
            team_id=web3_team.id,
            title="Blockchain Analytics Platform",
            summary="Платформа для анализа блокчейн данных и мониторинга DeFi протоколов",
            repo_url="https://github.com/alexj/blockchain-analytics",
            demo_url="https://demo.analytics.com",
            video_url="https://youtube.com/watch?v=example3",
            status=SubmissionStatus.APPROVED
        )
    ]
    
    for submission in submissions:
        existing_submission = db.query(Submission).filter(Submission.title == submission.title).first()
        if not existing_submission:
            db.add(submission)
    
    db.commit()
    
    # Create sample posts
    posts = [
        Post(
            title="Добро пожаловать на Decentrathon 4.0!",
            slug="welcome-to-decentrathon-4",
            excerpt="Мы рады приветствовать вас на крупнейшем хакатоне по блокчейну и децентрализованным технологиям",
            content_md="""# Добро пожаловать на Decentrathon 4.0!

Мы рады приветствовать вас на крупнейшем хакатоне по блокчейну и децентрализованным технологиям.

## Что вас ждет:

- 48 часов интенсивной разработки
- Экспертные менторы и жюри
- Призовой фонд $50,000
- Возможности для инвестиций
- Сеть контактов в индустрии

## Как принять участие:

1. Зарегистрируйтесь на сайте
2. Создайте или присоединитесь к команде
3. Подайте заявку на участие
4. Начните разработку!

Удачи всем участникам! 🚀""",
            cover_image="/assets/post-cover-1.jpg",
            published_at=datetime.utcnow() - timedelta(days=7),
            is_published=True
        ),
        Post(
            title="Объявлены треки хакатона",
            slug="hackathon-tracks-announced",
            excerpt="Узнайте о четырех основных треках Decentrathon 4.0 и выберите направление для вашего проекта",
            content_md="""# Объявлены треки хакатона

Мы рады объявить четыре основных трека Decentrathon 4.0:

## 1. DeFi & DEX
Создавайте децентрализованные финансовые протоколы, биржи и инструменты для управления ликвидностью.

## 2. NFT & Metaverse
Развивайте экосистему NFT, создавайте виртуальные миры и цифровые активы.

## 3. Web3 Infrastructure
Стройте инфраструктуру для децентрализованного интернета и инструменты разработки.

## 4. Social Impact
Используйте блокчейн для решения социальных проблем и создания позитивного воздействия.

Выберите трек, который вас вдохновляет, и создавайте будущее!""",
            cover_image="/assets/post-cover-2.jpg",
            published_at=datetime.utcnow() - timedelta(days=5),
            is_published=True
        ),
        Post(
            title="Партнеры и спонсоры",
            slug="partners-and-sponsors",
            excerpt="Знакомьтесь с нашими партнерами и спонсорами, которые поддерживают Decentrathon 4.0",
            content_md="""# Партнеры и спонсоры

Мы благодарим наших партнеров и спонсоров за поддержку Decentrathon 4.0:

## Главные партнеры
- **Ethereum Foundation** - Поддержка экосистемы Ethereum
- **Polygon** - Масштабируемость блокчейна
- **Chainlink** - Oracle решения

## Технические партнеры
- **Alchemy** - Инфраструктура Web3
- **Infura** - API для блокчейна
- **The Graph** - Индексирование данных

## Инвестиционные партнеры
- **Andreessen Horowitz** - Венчурный капитал
- **Coinbase Ventures** - Криптовалютные инвестиции
- **Binance Labs** - Инкубатор проектов

Спасибо за вашу поддержку!""",
            cover_image="/assets/post-cover-3.jpg",
            published_at=datetime.utcnow() - timedelta(days=3),
            is_published=True
        )
    ]
    
    for post in posts:
        existing_post = db.query(Post).filter(Post.slug == post.slug).first()
        if not existing_post:
            db.add(post)
    
    db.commit()
    
    # Create sample events
    events = [
        Event(
            starts_at=datetime.utcnow() + timedelta(days=1, hours=9),
            ends_at=datetime.utcnow() + timedelta(days=1, hours=10),
            title="Открытие хакатона",
            location="Главный зал",
            track="Общее",
            description="Приветствие участников и презентация программы"
        ),
        Event(
            starts_at=datetime.utcnow() + timedelta(days=1, hours=11),
            ends_at=datetime.utcnow() + timedelta(days=1, hours=12),
            title="Презентация треков",
            location="Конференц-зал A",
            track="Общее",
            description="Детальное описание каждого трека и примеры проектов"
        ),
        Event(
            starts_at=datetime.utcnow() + timedelta(days=1, hours=14),
            ends_at=datetime.utcnow() + timedelta(days=1, hours=15),
            title="Формирование команд",
            location="Зона нетворкинга",
            track="Общее",
            description="Время для знакомства и создания команд"
        ),
        Event(
            starts_at=datetime.utcnow() + timedelta(days=2, hours=14),
            ends_at=datetime.utcnow() + timedelta(days=2, hours=15),
            title="Промежуточные презентации",
            location="Конференц-зал B",
            track="Общее",
            description="Презентация прогресса команд"
        ),
        Event(
            starts_at=datetime.utcnow() + timedelta(days=3, hours=14),
            ends_at=datetime.utcnow() + timedelta(days=3, hours=16),
            title="Финальные презентации",
            location="Главный зал",
            track="Общее",
            description="Презентация готовых проектов жюри"
        ),
        Event(
            starts_at=datetime.utcnow() + timedelta(days=3, hours=16),
            ends_at=datetime.utcnow() + timedelta(days=3, hours=17),
            title="Подведение итогов и награждение",
            location="Главный зал",
            track="Общее",
            description="Объявление победителей и вручение призов"
        )
    ]
    
    for event in events:
        existing_event = db.query(Event).filter(Event.title == event.title).first()
        if not existing_event:
            db.add(event)
    
    db.commit()
    
    # Create sample partners
    partners = [
        Partner(
            name="Ethereum Foundation",
            logo_url="/assets/partners/ethereum.png",
            website="https://ethereum.org",
            tier="platinum"
        ),
        Partner(
            name="Polygon",
            logo_url="/assets/partners/polygon.png",
            website="https://polygon.technology",
            tier="platinum"
        ),
        Partner(
            name="Chainlink",
            logo_url="/assets/partners/chainlink.png",
            website="https://chain.link",
            tier="gold"
        ),
        Partner(
            name="Alchemy",
            logo_url="/assets/partners/alchemy.png",
            website="https://alchemy.com",
            tier="gold"
        ),
        Partner(
            name="Infura",
            logo_url="/assets/partners/infura.png",
            website="https://infura.io",
            tier="silver"
        ),
        Partner(
            name="The Graph",
            logo_url="/assets/partners/thegraph.png",
            website="https://thegraph.com",
            tier="silver"
        )
    ]
    
    for partner in partners:
        existing_partner = db.query(Partner).filter(Partner.name == partner.name).first()
        if not existing_partner:
            db.add(partner)
    
    db.commit()
    
    print("✅ Fixtures created successfully!")
    print(f"Created {len(users)} users")
    print(f"Created {len(teams)} teams")
    print(f"Created {len(submissions)} submissions")
    print(f"Created {len(posts)} posts")
    print(f"Created {len(events)} events")
    print(f"Created {len(partners)} partners")

