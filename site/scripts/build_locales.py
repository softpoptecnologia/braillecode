"""Gera locale/*/LC_MESSAGES/django.po e django.mo (en, es, fr, ru, zh_Hans)."""
from __future__ import annotations

from pathlib import Path
import sys

import polib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from yrl_translations import YRL  # noqa: E402

# Gera em site/locale e também em apps/core/locale (vai no deploy do apps/).
LOCALE_TARGETS = [
    ROOT / 'locale',
    ROOT / 'apps' / 'core' / 'locale',
]

# msgid (pt-BR) -> translations
CATALOG: dict[str, dict[str, str]] = {
    'Computação para todos': {
        'en': 'Computing for everyone',
        'es': 'Computación para todos',
        'fr': 'L’informatique pour tous',
        'ru': 'Вычисления для всех',
        'zh-hans': '人人可用的计算教育',
    },
    'Computação para todos.': {
        'en': 'Computing for everyone.',
        'es': 'Computación para todos.',
        'fr': 'L’informatique pour tous.',
        'ru': 'Вычисления для всех.',
        'zh-hans': '人人可用的计算教育。',
    },
    'Pular para o conteúdo': {
        'en': 'Skip to content',
        'es': 'Saltar al contenido',
        'fr': 'Aller au contenu',
        'ru': 'Перейти к содержимому',
        'zh-hans': '跳到内容',
    },
    'Menu': {
        'en': 'Menu',
        'es': 'Menú',
        'fr': 'Menu',
        'ru': 'Меню',
        'zh-hans': '菜单',
    },
    'Principal': {
        'en': 'Main',
        'es': 'Principal',
        'fr': 'Principal',
        'ru': 'Основное',
        'zh-hans': '主导航',
    },
    'Idioma': {
        'en': 'Language',
        'es': 'Idioma',
        'fr': 'Langue',
        'ru': 'Язык',
        'zh-hans': '语言',
    },
    'Solicitar demonstração': {
        'en': 'Request a demo',
        'es': 'Solicitar demostración',
        'fr': 'Demander une démonstration',
        'ru': 'Запросить демонстрацию',
        'zh-hans': '申请演示',
    },
    'Kits': {
        'en': 'Kits',
        'es': 'Kits',
        'fr': 'Kits',
        'ru': 'Наборы',
        'zh-hans': '套件',
    },
    'Aplicativo': {
        'en': 'App',
        'es': 'Aplicación',
        'fr': 'Application',
        'ru': 'Приложение',
        'zh-hans': '应用',
    },
    'Como funciona': {
        'en': 'How it works',
        'es': 'Cómo funciona',
        'fr': 'Comment ça marche',
        'ru': 'Как это работает',
        'zh-hans': '如何运作',
    },
    'Academy': {
        'en': 'Academy',
        'es': 'Academy',
        'fr': 'Academy',
        'ru': 'Academy',
        'zh-hans': 'Academy',
    },
    'BNCC': {
        'en': 'BNCC',
        'es': 'BNCC',
        'fr': 'BNCC',
        'ru': 'BNCC',
        'zh-hans': 'BNCC',
    },
    'Instituições': {
        'en': 'Institutions',
        'es': 'Instituciones',
        'fr': 'Institutions',
        'ru': 'Учреждения',
        'zh-hans': '机构',
    },
    'Rodapé': {
        'en': 'Footer',
        'es': 'Pie de página',
        'fr': 'Pied de page',
        'ru': 'Подвал',
        'zh-hans': '页脚',
    },
    'Nossos kits': {
        'en': 'Our kits',
        'es': 'Nuestros kits',
        'fr': 'Nos kits',
        'ru': 'Наши наборы',
        'zh-hans': '我们的套件',
    },
    'Para escolas e governos': {
        'en': 'For schools and governments',
        'es': 'Para escuelas y gobiernos',
        'fr': 'Pour les écoles et les gouvernements',
        'ru': 'Для школ и органов власти',
        'zh-hans': '面向学校与政府',
    },
    'Ciência e inovação': {
        'en': 'Science and innovation',
        'es': 'Ciencia e innovación',
        'fr': 'Science et innovation',
        'ru': 'Наука и инновации',
        'zh-hans': '科学与创新',
    },
    'Quem somos': {
        'en': 'About us',
        'es': 'Quiénes somos',
        'fr': 'Qui sommes-nous',
        'ru': 'О нас',
        'zh-hans': '关于我们',
    },
    'Contato': {
        'en': 'Contact',
        'es': 'Contacto',
        'fr': 'Contact',
        'ru': 'Контакты',
        'zh-hans': '联系',
    },
    'Privacidade': {
        'en': 'Privacy',
        'es': 'Privacidad',
        'fr': 'Confidentialité',
        'ru': 'Конфиденциальность',
        'zh-hans': '隐私',
    },
    'Leve a BrailleCode para sua escola.': {
        'en': 'Bring BrailleCode to your school.',
        'es': 'Lleve BrailleCode a su escuela.',
        'fr': 'Apportez BrailleCode à votre école.',
        'ru': 'Приведите BrailleCode в свою школу.',
        'zh-hans': '把 BrailleCode 带到您的学校。',
    },
    'Fale com nossa equipe': {
        'en': 'Talk to our team',
        'es': 'Hable con nuestro equipo',
        'fr': 'Parlez à notre équipe',
        'ru': 'Свяжитесь с нашей командой',
        'zh-hans': '联系我们的团队',
    },
    'Preferências de acessibilidade': {
        'en': 'Accessibility preferences',
        'es': 'Preferencias de accesibilidad',
        'fr': 'Préférences d’accessibilité',
        'ru': 'Настройки доступности',
        'zh-hans': '无障碍偏好',
    },
    'Educação sem barreiras': {
        'en': 'Education without barriers',
        'es': 'Educación sin barreras',
        'fr': 'Une éducation sans barrières',
        'ru': 'Образование без барьеров',
        'zh-hans': '无障碍教育',
    },
    'Diminuir texto': {
        'en': 'Decrease text size',
        'es': 'Reducir texto',
        'fr': 'Réduire le texte',
        'ru': 'Уменьшить текст',
        'zh-hans': '缩小文字',
    },
    'Aumentar texto': {
        'en': 'Increase text size',
        'es': 'Aumentar texto',
        'fr': 'Agrandir le texte',
        'ru': 'Увеличить текст',
        'zh-hans': '放大文字',
    },
    'Alto contraste': {
        'en': 'High contrast',
        'es': 'Alto contraste',
        'fr': 'Contraste élevé',
        'ru': 'Высокий контраст',
        'zh-hans': '高对比度',
    },
    'Reduzir movimento': {
        'en': 'Reduce motion',
        'es': 'Reducir movimiento',
        'fr': 'Réduire les animations',
        'ru': 'Уменьшить движение',
        'zh-hans': '减少动效',
    },
    'Comercial': {
        'en': 'Sales',
        'es': 'Comercial',
        'fr': 'Commercial',
        'ru': 'Коммерция',
        'zh-hans': '商务',
    },
    'Fale com a BrailleCode': {
        'en': 'Talk to BrailleCode',
        'es': 'Hable con BrailleCode',
        'fr': 'Parlez à BrailleCode',
        'ru': 'Свяжитесь с BrailleCode',
        'zh-hans': '联系 BrailleCode',
    },
    'Converse pelo WhatsApp ou envie uma solicitação institucional. Não coletamos dados de estudantes.': {
        'en': 'Chat on WhatsApp or send an institutional request. We do not collect student data.',
        'es': 'Hable por WhatsApp o envíe una solicitud institucional. No recopilamos datos de estudiantes.',
        'fr': 'Discutez sur WhatsApp ou envoyez une demande institutionnelle. Nous ne collectons pas de données d’élèves.',
        'ru': 'Напишите в WhatsApp или отправьте институциональный запрос. Мы не собираем данные учеников.',
        'zh-hans': '通过 WhatsApp 联系或提交机构申请。我们不收集学生数据。',
    },
    'Resposta rápida da equipe': {
        'en': 'Quick reply from our team',
        'es': 'Respuesta rápida del equipo',
        'fr': 'Réponse rapide de l’équipe',
        'ru': 'Быстрый ответ команды',
        'zh-hans': '团队快速回复',
    },
    'Ou escreva para': {
        'en': 'Or write to',
        'es': 'O escriba a',
        'fr': 'Ou écrivez à',
        'ru': 'Или напишите на',
        'zh-hans': '或发邮件至',
    },
    'Temas de atendimento': {
        'en': 'Support topics',
        'es': 'Temas de atención',
        'fr': 'Thèmes d’assistance',
        'ru': 'Темы обращений',
        'zh-hans': '服务主题',
    },
    'Kits e aquisição': {
        'en': 'Kits and purchasing',
        'es': 'Kits y adquisición',
        'fr': 'Kits et acquisition',
        'ru': 'Наборы и закупка',
        'zh-hans': '套件与采购',
    },
    'Demonstração': {
        'en': 'Demo',
        'es': 'Demostración',
        'fr': 'Démonstration',
        'ru': 'Демонстрация',
        'zh-hans': '演示',
    },
    'Formação docente': {
        'en': 'Teacher training',
        'es': 'Formación docente',
        'fr': 'Formation des enseignants',
        'ru': 'Подготовка учителей',
        'zh-hans': '教师培训',
    },
    'Implantação em rede': {
        'en': 'Network rollout',
        'es': 'Implementación en red',
        'fr': 'Déploiement en réseau',
        'ru': 'Внедрение в сети',
        'zh-hans': '网络部署',
    },
    'Projeto-piloto': {
        'en': 'Pilot project',
        'es': 'Proyecto piloto',
        'fr': 'Projet pilote',
        'ru': 'Пилотный проект',
        'zh-hans': '试点项目',
    },
    'Parceria': {
        'en': 'Partnership',
        'es': 'Alianza',
        'fr': 'Partenariat',
        'ru': 'Партнёрство',
        'zh-hans': '合作',
    },
    'Aviso de privacidade →': {
        'en': 'Privacy notice →',
        'es': 'Aviso de privacidad →',
        'fr': 'Avis de confidentialité →',
        'ru': 'Уведомление о конфиденциальности →',
        'zh-hans': '隐私声明 →',
    },
    'Solicitação institucional': {
        'en': 'Institutional request',
        'es': 'Solicitud institucional',
        'fr': 'Demande institutionnelle',
        'ru': 'Институциональный запрос',
        'zh-hans': '机构申请',
    },
    'Gera um protocolo de acompanhamento. Campos com * são obrigatórios.': {
        'en': 'Creates a tracking protocol. Fields marked with * are required.',
        'es': 'Genera un protocolo de seguimiento. Los campos con * son obligatorios.',
        'fr': 'Génère un protocole de suivi. Les champs marqués d’un * sont obligatoires.',
        'ru': 'Создаёт протокол сопровождения. Поля с * обязательны.',
        'zh-hans': '生成跟进编号。标有 * 的字段为必填。',
    },
    'Enviar solicitação': {
        'en': 'Submit request',
        'es': 'Enviar solicitud',
        'fr': 'Envoyer la demande',
        'ru': 'Отправить запрос',
        'zh-hans': '提交申请',
    },
    'Solicitação registrada': {
        'en': 'Request registered',
        'es': 'Solicitud registrada',
        'fr': 'Demande enregistrée',
        'ru': 'Запрос зарегистрирован',
        'zh-hans': '申请已登记',
    },
    'Confirmação': {
        'en': 'Confirmation',
        'es': 'Confirmación',
        'fr': 'Confirmation',
        'ru': 'Подтверждение',
        'zh-hans': '确认',
    },
    'Manifestação registrada': {
        'en': 'Interest registered',
        'es': 'Manifestación registrada',
        'fr': 'Manifestation enregistrée',
        'ru': 'Заявка зарегистрирована',
        'zh-hans': '意向已登记',
    },
    'Seu protocolo é <strong>%(protocol)s</strong>.': {
        'en': 'Your protocol is <strong>%(protocol)s</strong>.',
        'es': 'Su protocolo es <strong>%(protocol)s</strong>.',
        'fr': 'Votre protocole est <strong>%(protocol)s</strong>.',
        'ru': 'Ваш протокол: <strong>%(protocol)s</strong>.',
        'zh-hans': '您的编号是 <strong>%(protocol)s</strong>。',
    },
    'Recebemos o interesse de <strong>%(institution)s</strong>. Nossa equipe entrará em contato em breve.': {
        'en': 'We received interest from <strong>%(institution)s</strong>. Our team will contact you soon.',
        'es': 'Recibimos el interés de <strong>%(institution)s</strong>. Nuestro equipo se pondrá en contacto pronto.',
        'fr': 'Nous avons reçu l’intérêt de <strong>%(institution)s</strong>. Notre équipe vous contactera bientôt.',
        'ru': 'Мы получили запрос от <strong>%(institution)s</strong>. Наша команда скоро свяжется с вами.',
        'zh-hans': '我们已收到 <strong>%(institution)s</strong> 的意向。我们的团队将尽快联系您。',
    },
    'Continuar no WhatsApp com o protocolo': {
        'en': 'Continue on WhatsApp with the protocol',
        'es': 'Continuar en WhatsApp con el protocolo',
        'fr': 'Continuer sur WhatsApp avec le protocole',
        'ru': 'Продолжить в WhatsApp с протоколом',
        'zh-hans': '带着编号继续在 WhatsApp 沟通',
    },
    'Voltar ao início': {
        'en': 'Back to home',
        'es': 'Volver al inicio',
        'fr': 'Retour à l’accueil',
        'ru': 'Вернуться на главную',
        'zh-hans': '返回首页',
    },
    'Guarde o protocolo para referência. Evite reenviar o formulário atualizando a página.': {
        'en': 'Save the protocol for reference. Avoid resubmitting the form by refreshing the page.',
        'es': 'Guarde el protocolo como referencia. Evite reenviar el formulario al actualizar la página.',
        'fr': 'Conservez le protocole pour référence. Évitez de renvoyer le formulaire en actualisant la page.',
        'ru': 'Сохраните протокол для справки. Не отправляйте форму повторно, обновляя страницу.',
        'zh-hans': '请保存编号以备查阅。请勿通过刷新页面重复提交表单。',
    },
    'Selecione': {
        'en': 'Select',
        'es': 'Seleccione',
        'fr': 'Sélectionnez',
        'ru': 'Выберите',
        'zh-hans': '请选择',
    },
    'Não preencher': {
        'en': 'Do not fill',
        'es': 'No completar',
        'fr': 'Ne pas remplir',
        'ru': 'Не заполнять',
        'zh-hans': '请勿填写',
    },
    'Li e estou ciente do aviso de privacidade': {
        'en': 'I have read and accept the privacy notice',
        'es': 'He leído y acepto el aviso de privacidad',
        'fr': 'J’ai lu et j’accepte l’avis de confidentialité',
        'ru': 'Я прочитал(а) и принимаю уведомление о конфиденциальности',
        'zh-hans': '我已阅读并知晓隐私声明',
    },
    'Estado': {
        'en': 'State',
        'es': 'Estado',
        'fr': 'État',
        'ru': 'Штат',
        'zh-hans': '州',
    },
    'Nome do responsável': {
        'en': 'Contact name',
        'es': 'Nombre del responsable',
        'fr': 'Nom du responsable',
        'ru': 'Имя ответственного',
        'zh-hans': '负责人姓名',
    },
    'Instituição': {
        'en': 'Institution',
        'es': 'Institución',
        'fr': 'Institution',
        'ru': 'Учреждение',
        'zh-hans': '机构',
    },
    'Cargo': {
        'en': 'Role',
        'es': 'Cargo',
        'fr': 'Fonction',
        'ru': 'Должность',
        'zh-hans': '职务',
    },
    'Tipo de instituição': {
        'en': 'Institution type',
        'es': 'Tipo de institución',
        'fr': 'Type d’institution',
        'ru': 'Тип учреждения',
        'zh-hans': '机构类型',
    },
    'Cidade': {
        'en': 'City',
        'es': 'Ciudad',
        'fr': 'Ville',
        'ru': 'Город',
        'zh-hans': '城市',
    },
    'Estado / região': {
        'en': 'State / region',
        'es': 'Estado / región',
        'fr': 'État / région',
        'ru': 'Штат / регион',
        'zh-hans': '州 / 地区',
    },
    'Ex.: PE, California, Île-de-France': {
        'en': 'E.g.: CA, California, Île-de-France',
        'es': 'Ej.: PE, California, Île-de-France',
        'fr': 'Ex. : PE, California, Île-de-France',
        'ru': 'Напр.: PE, California, Île-de-France',
        'zh-hans': '例如：PE、California、Île-de-France',
    },
    'País do telefone': {
        'en': 'Phone country',
        'es': 'País del teléfono',
        'fr': 'Pays du téléphone',
        'ru': 'Страна телефона',
        'zh-hans': '电话国家/地区',
    },
    'E-mail': {
        'en': 'Email',
        'es': 'Correo electrónico',
        'fr': 'E-mail',
        'ru': 'Эл. почта',
        'zh-hans': '电子邮箱',
    },
    'Telefone / WhatsApp': {
        'en': 'Phone / WhatsApp',
        'es': 'Teléfono / WhatsApp',
        'fr': 'Téléphone / WhatsApp',
        'ru': 'Телефон / WhatsApp',
        'zh-hans': '电话 / WhatsApp',
    },
    'Informe o estado ou a região.': {
        'en': 'Enter the state or region.',
        'es': 'Indique el estado o la región.',
        'fr': 'Indiquez l’état ou la région.',
        'ru': 'Укажите штат или регион.',
        'zh-hans': '请填写州或地区。',
    },
    'Informe um telefone internacional válido com DDI.': {
        'en': 'Enter a valid international phone number with country code.',
        'es': 'Indique un teléfono internacional válido con indicativo.',
        'fr': 'Indiquez un téléphone international valide avec indicatif.',
        'ru': 'Укажите действительный международный телефон с кодом страны.',
        'zh-hans': '请填写含国家区号的有效国际电话。',
    },
    'Kit de interesse': {
        'en': 'Kit of interest',
        'es': 'Kit de interés',
        'fr': 'Kit d’intérêt',
        'ru': 'Интересующий набор',
        'zh-hans': '感兴趣的套件',
    },
    'Turmas estimadas': {
        'en': 'Estimated classes',
        'es': 'Turmas estimadas',
        'fr': 'Classes estimées',
        'ru': 'Оценка числа классов',
        'zh-hans': '预估班级数',
    },
    'Objetivo do contato': {
        'en': 'Contact objective',
        'es': 'Objetivo del contacto',
        'fr': 'Objectif du contact',
        'ru': 'Цель обращения',
        'zh-hans': '联系目的',
    },
    'Mensagem': {
        'en': 'Message',
        'es': 'Mensaje',
        'fr': 'Message',
        'ru': 'Сообщение',
        'zh-hans': '留言',
    },
    'Contexto da rede, turma ou prazo': {
        'en': 'Network, class or timeline context',
        'es': 'Contexto de la red, clase o plazo',
        'fr': 'Contexte du réseau, de la classe ou du délai',
        'ru': 'Контекст сети, класса или сроков',
        'zh-hans': '网络、班级或时间背景',
    },
    'Ainda não sei / vários kits': {
        'en': 'Not sure yet / several kits',
        'es': 'Aún no sé / varios kits',
        'fr': 'Je ne sais pas encore / plusieurs kits',
        'ru': 'Пока не знаю / несколько наборов',
        'zh-hans': '尚不确定 / 多个套件',
    },
    'Envio bloqueado.': {
        'en': 'Submission blocked.',
        'es': 'Envío bloqueado.',
        'fr': 'Envoi bloqué.',
        'ru': 'Отправка заблокирована.',
        'zh-hans': '提交已拦截。',
    },
    'É necessário aceitar o aviso de privacidade.': {
        'en': 'You must accept the privacy notice.',
        'es': 'Debe aceptar el aviso de privacidad.',
        'fr': 'Vous devez accepter l’avis de confidentialité.',
        'ru': 'Необходимо принять уведомление о конфиденциальности.',
        'zh-hans': '必须接受隐私声明。',
    },
    'Informe a UF com 2 letras.': {
        'en': 'Enter the 2-letter state code.',
        'es': 'Indique la UF con 2 letras.',
        'fr': 'Indiquez l’UF avec 2 lettres.',
        'ru': 'Укажите код штата из 2 букв.',
        'zh-hans': '请填写 2 位州代码。',
    },
    'Informe um telefone válido com DDD (10 ou 11 dígitos).': {
        'en': 'Enter a valid phone number with area code (10 or 11 digits).',
        'es': 'Indique un teléfono válido con DDD (10 u 11 dígitos).',
        'fr': 'Indiquez un téléphone valide avec indicatif (10 ou 11 chiffres).',
        'ru': 'Укажите действительный телефон с кодом региона (10 или 11 цифр).',
        'zh-hans': '请填写含区号的有效电话（10 或 11 位数字）。',
    },
    'Não foi possível enviar a solicitação.': {
        'en': 'Could not submit the request.',
        'es': 'No fue posible enviar la solicitud.',
        'fr': 'Impossible d’envoyer la demande.',
        'ru': 'Не удалось отправить запрос.',
        'zh-hans': '无法提交申请。',
    },
    'Solicitação registrada. Protocolo %(protocol)s.': {
        'en': 'Request registered. Protocol %(protocol)s.',
        'es': 'Solicitud registrada. Protocolo %(protocol)s.',
        'fr': 'Demande enregistrée. Protocole %(protocol)s.',
        'ru': 'Запрос зарегистрирован. Протокол %(protocol)s.',
        'zh-hans': '申请已登记。编号 %(protocol)s。',
    },
    'Protocolo não encontrado.': {
        'en': 'Protocol not found.',
        'es': 'Protocolo no encontrado.',
        'fr': 'Protocole introuvable.',
        'ru': 'Протокол не найден.',
        'zh-hans': '未找到编号。',
    },
    'Consulte sua equipe com o protocolo informado.': {
        'en': 'Share the protocol with your team.',
        'es': 'Consulte a su equipo con el protocolo informado.',
        'fr': 'Consultez votre équipe avec le protocole indiqué.',
        'ru': 'Сообщите протокол своей команде.',
        'zh-hans': '请将编号告知您的团队。',
    },
    'Olá! Acabei de registrar a manifestação de interesse %(protocol)s no site da BrailleCode e gostaria de conversar.': {
        'en': 'Hi! I just registered interest %(protocol)s on the BrailleCode website and would like to talk.',
        'es': '¡Hola! Acabo de registrar la manifestación de interés %(protocol)s en el sitio de BrailleCode y me gustaría conversar.',
        'fr': 'Bonjour ! Je viens d’enregistrer la manifestation d’intérêt %(protocol)s sur le site BrailleCode et je souhaiterais échanger.',
        'ru': 'Здравствуйте! Я только что зарегистрировал(а) заявку %(protocol)s на сайте BrailleCode и хотел(а) бы поговорить.',
        'zh-hans': '您好！我刚在 BrailleCode 网站登记了意向 %(protocol)s，希望进一步沟通。',
    },
    'Escola pública': {
        'en': 'Public school',
        'es': 'Escuela pública',
        'fr': 'École publique',
        'ru': 'Государственная школа',
        'zh-hans': '公立学校',
    },
    'Escola privada': {
        'en': 'Private school',
        'es': 'Escuela privada',
        'fr': 'École privée',
        'ru': 'Частная школа',
        'zh-hans': '私立学校',
    },
    'Secretaria municipal': {
        'en': 'Municipal education office',
        'es': 'Secretaría municipal',
        'fr': 'Secrétariat municipal',
        'ru': 'Муниципальный департамент',
        'zh-hans': '市政教育局',
    },
    'Secretaria estadual': {
        'en': 'State education office',
        'es': 'Secretaría estatal',
        'fr': 'Secrétariat d’État',
        'ru': 'Штатный департамент',
        'zh-hans': '州教育局',
    },
    'Rede de ensino': {
        'en': 'School network',
        'es': 'Red de enseñanza',
        'fr': 'Réseau scolaire',
        'ru': 'Образовательная сеть',
        'zh-hans': '教育网络',
    },
    'Órgão governamental': {
        'en': 'Government body',
        'es': 'Organismo gubernamental',
        'fr': 'Organisme gouvernemental',
        'ru': 'Государственный орган',
        'zh-hans': '政府机构',
    },
    'Programa de inclusão / AEE': {
        'en': 'Inclusion program / AEE',
        'es': 'Programa de inclusión / AEE',
        'fr': 'Programme d’inclusion / AEE',
        'ru': 'Программа инклюзии / AEE',
        'zh-hans': '融合教育项目 / AEE',
    },
    'Outro': {
        'en': 'Other',
        'es': 'Otro',
        'fr': 'Autre',
        'ru': 'Другое',
        'zh-hans': '其他',
    },
    'Aquisição de kits': {
        'en': 'Kit purchase',
        'es': 'Adquisición de kits',
        'fr': 'Acquisition de kits',
        'ru': 'Закупка наборов',
        'zh-hans': '采购套件',
    },
    'Formação de professores': {
        'en': 'Teacher training',
        'es': 'Formación de profesores',
        'fr': 'Formation des enseignants',
        'ru': 'Подготовка преподавателей',
        'zh-hans': '教师培训',
    },
    'Parceria institucional': {
        'en': 'Institutional partnership',
        'es': 'Alianza institucional',
        'fr': 'Partenariat institutionnel',
        'ru': 'Институциональное партнёрство',
        'zh-hans': '机构合作',
    },
    'Coletamos apenas dados institucionais necessários para responder manifestações de interesse. Não coletamos dados de estudantes.': {
        'en': 'We only collect institutional data needed to respond to interest requests. We do not collect student data.',
        'es': 'Recopilamos solo datos institucionales necesarios para responder manifestaciones de interés. No recopilamos datos de estudiantes.',
        'fr': 'Nous collectons uniquement les données institutionnelles nécessaires pour répondre aux manifestations d’intérêt. Nous ne collectons pas de données d’élèves.',
        'ru': 'Мы собираем только институциональные данные, необходимые для ответа на заявки. Мы не собираем данные учеников.',
        'zh-hans': '我们仅收集回复意向所需的机构数据。我们不收集学生数据。',
    },
}

LANG_DIRS = {
    'en': 'en',
    'es': 'es',
    'fr': 'fr',
    'ru': 'ru',
    'zh-hans': 'zh_Hans',
    'yrl': 'yrl',  # Nheengatu / Tupi
}


def _msgstr(msgid: str, lang: str, translations: dict[str, str]) -> str:
    if lang == 'yrl':
        return YRL.get(msgid) or translations.get('en') or msgid
    return translations[lang]


def build() -> None:
    missing_yrl = [m for m in CATALOG if m not in YRL]
    if missing_yrl:
        print(f'AVISO: {len(missing_yrl)} msgid sem Tupi/Nheengatu (fallback EN/PT)')
    for locale_root in LOCALE_TARGETS:
        for lang, folder in LANG_DIRS.items():
            po = polib.POFile()
            po.metadata = {
                'Project-Id-Version': 'BrailleCode',
                'Language': lang,
                'MIME-Version': '1.0',
                'Content-Type': 'text/plain; charset=UTF-8',
                'Content-Transfer-Encoding': '8bit',
            }
            for msgid, translations in CATALOG.items():
                entry = polib.POEntry(
                    msgid=msgid,
                    msgstr=_msgstr(msgid, lang, translations),
                )
                po.append(entry)
            out_dir = locale_root / folder / 'LC_MESSAGES'
            out_dir.mkdir(parents=True, exist_ok=True)
            po_path = out_dir / 'django.po'
            mo_path = out_dir / 'django.mo'
            po.save(str(po_path))
            po.save_as_mofile(str(mo_path))
            print(f'Wrote {po_path.relative_to(ROOT)} and .mo ({len(po)} strings)')


if __name__ == '__main__':
    build()
