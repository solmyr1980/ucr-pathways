"""Reviewed contributions to one question. See zeeland.md for the selection rules."""

FOUNDATIONS = ('Six environmental courses connect sea-level rise to Zeeland’s coast, towns and water systems. '
               'Everyone also takes Personal & Professional Development in year one.')
OVERLAP = ('Economics requires Research Methods & Statistics for Public Economics. '
           'It stays as a prerequisite even when you skip Mathematics and Statistics.')

# The slides introduce two pairs together. Their independent bits still let a student
# choose either member without requiring the other. Colours are accents, never labels.
GROUPS = [
    dict(key=key, label=label, short=short, bit=bit, step=step, color=color, why=why)
    for key, label, short, bit, step, color, why in [
        ('env', 'Environmental Science and Sustainability', 'Environment', 0, 1, '#206C61',
         'Compare engineered defences and natural buffers along Zeeland’s coast.'),
        ('econ', 'Economics', 'Economics', 1, 2, '#90491F',
         'Consider how to pay for protection and who benefits.'),
        ('math', 'Mathematics and Statistics', 'Maths & statistics', 2, 3, '#475388',
         'Estimate flood probabilities and show the limits of a forecast.'),
        ('phil', 'Philosophy', 'Philosophy', 4, 4, '#74488A',
         'Weigh present costs against duties to future residents.'),
        ('law', 'Law', 'Law', 8, 5, '#753550',
         'Examine legal powers, property rights and liability.'),
        ('poli', 'Political Science', 'Politics', 16, 5, '#983E2F',
         'Ask how competing proposals become public policy.'),
        ('soc', 'Sociology', 'Sociology', 32, 6, '#7C6018',
         'Examine unequal risks and how residents organise.'),
        ('comm', 'Communication', 'Communication', 64, 6, '#923E6C',
         'Explore how people interpret messages about climate risks.'),
    ]
]
STEPS = [
    'Which parts of Zeeland face flooding, and how could towns protect them?',
    'What would protection cost, and who would pay?',
    'How likely is a flood, and how uncertain is that estimate?',
    'What do we owe the people who will live here in fifty years?',
    'Who can decide where to build, and which rules guide that choice?',
    'Whose voices are heard, and how do communities respond?',
]

# A 0 weight reserves a supporting course for the original slide curriculum.
# Positive weights compare the usefulness of additional courses in alternatives.
# The separate list of anchors prevents a perspective from becoming token support.
POOL = {}


def add(group, code, weight, role, why):
    if code in POOL:
        raise ValueError(f'Duplicate course {code}')
    POOL[code] = dict(group=group, weight=weight, role=role, why=why)


add('core', 'ACCPPDE101', 1, 'Compulsory',
    'All students take this first-year course in academic skills, personal development and civic engagement.')
add('env', 'ENSGATE101', 10, 'Foundation',
    'Read graphs of environmental change and interpret uncertainty. This course also prepares you for Earth Observation.')
add('env', 'ENSENVI112', 10, 'Foundation',
    'Apply approaches to natural hazards to compare exposure, possible damage and ways to reduce risk.')
add('env', 'ENSSUST111', 10, 'Foundation',
    'Connect sea-level rise with its effects on buildings, transport and climate adaptation.')
add('env', 'ENSENVI211', 10, 'Foundation',
    'Use geographical information systems and remote sensing to map places exposed to flooding.')
add('env', 'ENSDELT111', 10, 'Foundation',
    'Explore how natural processes can protect coasts, cities and ports, drawing on water management in Walcheren.')
add('env', 'ENSDELT211', 10, 'Foundation',
    'Compare engineered and nature-based responses to flooding and salinisation in Zeeland.')
add('env', 'ENSGATE201', 5, 'Preparation',
    'Study wave behaviour and how materials respond to stress. This course opens the way to Spatial Planning.')
add('env', 'ENSSUST315', 10, 'Application',
    'Use spatial analysis for disaster response and environmental monitoring to compare sites for intervention.')
add('env', 'ENSENVI212', 9, 'Application',
    'Investigate salt in soils and examine shallow aquifers to understand threats to freshwater supplies.')
add('env', 'ENSENVI213', 7, 'Method',
    'Use Earth-system models to trace interactions between water, land and the atmosphere as climate changes.')
add('env', 'ENSENVI311', 6, 'Method',
    'Examine interactions between water, rocks and soils to interpret water quality after inundation.')
add('env', 'ENSECOL112', 6, 'Application',
    'Use conservation planning to assess how new barriers might divide coastal habitats.')
add('env', 'ENSECOL212', 7, 'Method',
    'Model ecological responses to changing conditions in habitats that provide natural flood protection.')
add('env', 'ENSECOL311', 9, 'Application',
    'Examine how sea-level rise affects shores, estuaries and the organisms living there.')
add('env', 'ENSSUST112', 5, 'Method',
    'Compare the environmental effects of materials for flood defences from extraction through disposal.')
add('env', 'ENSENVI111', 4, 'Supporting study',
    'Study sedimentation and geological change to interpret how coastal land forms over time.')

add('econ', 'BENECON111', 9, 'Preparation',
    'Use costs and choices to explain why households might invest different amounts in protection.')
add('econ', 'BENECON311', 10, 'Application',
    'Use public goods, taxation and equity to compare ways of paying for shared flood defences.')
add('econ', 'BENECON212', 9, 'Application',
    'Apply choice under uncertainty and externalities to decisions that shift flood risk to neighbours.')
add('econ', 'BENECON314', 8, 'Application',
    'Ask how biases and the framing of flood risks affect decisions to prepare.')
add('econ', 'BENECON312', 8, 'Method',
    'Use tools for prediction and causal analysis to test claims about the economic effects of protection.')
add('econ', 'BENECON211', 0, 'Supporting study',
    'Study fiscal policy and inflation as background to the cost of long-term public investment.')

add('math', 'BENGATE102', 8, 'Method',
    'Use sampling and estimation to judge evidence from surveys of residents. This course also unlocks Public Economics.')
add('math', 'DISGATE102', 9, 'Preparation',
    'Use calculus to model change over time and prepare for Probability & Statistics.')
add('math', 'DISMATH314', 10, 'Method',
    'Use probability distributions and confidence intervals to express uncertainty in risk estimates.')
add('math', 'HCBPSYC211', 6, 'Method',
    'Transfer statistical methods from behavioural research to the study of how people respond to risk.')
add('math', 'DISMATH213', 8, 'Method',
    'Test how sensitive a numerical model of changing water levels is to its assumptions.')
add('math', 'DISMATH211', 5, 'Method',
    'Use least-squares approximation to fit trends to observations of environmental change.')

add('phil', 'GOSPHIL111', 8, 'Preparation',
    'Learn to test arguments about duty and consequences before comparing ethical theories.')
add('phil', 'GOSPHIL212', 10, 'Application',
    'Apply ethical theories to the choice between protecting people today and reducing future harm.')
add('phil', 'GOSPHIL311', 6, 'Supporting study',
    'Examine how fear and political anger affect judgements about risks to homes and communities.')
add('phil', 'GOSPHIL313', 0, 'Supporting study',
    'Use ideas about agency, luck and moral responsibility to ask who bears responsibility for avoidable harm.')

add('law', 'GOSGATE102', 10, 'Foundation',
    'Distinguish public powers from private rights when changes to land use affect homes.')
add('law', 'GOSLAWJ213', 9, 'Application',
    'Examine public participation, fair procedures and remedies when residents contest a decision.')
add('law', 'GOSLAWJ311', 9, 'Application',
    'Use comparative property and tort law to examine damage, liability and restrictions on land use.')
add('law', 'GOSLAWJ212', 5, 'Supporting study',
    'Consider how international environmental obligations might shape cooperation in a shared estuary.')
add('law', 'GOSLAWJ312', 7, 'Supporting study',
    'Trace how the EU and member states divide legal powers and how people can seek remedies.')

add('poli', 'GOSPOLI111', 8, 'Preparation',
    'Examine the authority to make decisions that bind everyone in a town.')
add('poli', 'GOSPOLI112', 8, 'Preparation',
    'Use comparative politics to examine how institutions and interest groups shape local priorities.')
add('poli', 'GOSPOLI312', 10, 'Method',
    'Transfer policy analysis from a case on sugar to the steps involved in adopting an adaptation plan.')
add('poli', 'ENSDELT312', 10, 'Application',
    'Study decisions about freshwater and apply a governance framework to a Zeeland issue.')
add('poli', 'GOSPOLI311', 6, 'Supporting study',
    'Trace how interests can shape EU decisions and how governments implement common policies.')

add('soc', 'GOSSOCI215', 10, 'Application',
    'Use environmental justice cases to ask who faces greater risks and who can mobilise for change.')
add('soc', 'GOSSOCI111', 7, 'Preparation',
    'Use social inequality and networks to examine differences in people’s ability to respond to flooding.')
add('soc', 'GOSSOCI212', 9, 'Method',
    'Design interviews and focus groups to learn which concerns public consultations may miss.')
add('soc', 'GOSSOCI311', 8, 'Application',
    'Study social trust and civic organisations to explain how residents can coordinate a response.')

add('comm', 'MCCCOMM212', 10, 'Application',
    'Compare how different climate messages frame the case for changing the way a town prepares.')
add('comm', 'MCCCOMM111', 8, 'Preparation',
    'Use storytelling and argument to communicate about Zeeland’s climate and communities.')
add('comm', 'MCCCOMM311', 9, 'Application',
    'Examine the ethics of persuasion and how the framing of a message can influence public action.')
add('comm', 'MCCMEDI212', 8, 'Application',
    'Analyse how images and stories about environmental risks shape public debate.')
