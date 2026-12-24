"""Soft skills are handled separately: they never count in the match score
and are never shown as missing. The score is technical skills only."""

_TECHNICAL = (
    'ms-office', 'ms office', 'microsoft', 'ms excel', 'powerpoint', 'power point',
    'ppt', 'word', 'python', 'sql', 'java', 'javascript', 'typescript', 'api',
    'software', 'programming', 'coding', 'database', 'cloud', 'docker', 'git',
    'machine learning', 'data analysis', 'crm', 'sap', 'tally', 'accounting',
)

_SOFT = (
    'communication', 'verbal', 'written communication', 'interpersonal',
    'teamwork', 'team player', 'team-oriented', 'team oriented', 'collaboration',
    'leadership', 'negotiation', 'persuasion', 'sales', 'prospecting', 'closing',
    'result oriented', 'result-oriented', 'target-driven', 'target driven',
    'self-motivated', 'self motivated', 'motivated', 'attitude', 'adaptability',
    'flexibility', 'time management', 'problem solving', 'critical thinking',
    'creativity', 'attention to detail', 'work ethic', 'punctual', 'discipline',
    'confidence', 'presentation skills', 'public speaking', 'customer service',
    'client relationship', 'relationship building', 'networking', 'english',
    'hindi', 'language skills', 'internet savvy', 'quick learner', 'fast learner',
    'multitasking', 'organizational', 'organisation', 'organization skills',
    'decision making', 'emotional intelligence', 'empathy', 'patience',
    'stress management', 'people skills', 'soft skill',
)

def is_soft_skill(skill) -> bool:
    s = str(skill).lower().strip()
    if not s:
        return False
    if any(k in s for k in _TECHNICAL):
        return False
    return any(k in s for k in _SOFT)

def split_skills(skills):
    technical, soft = [], []
    for s in skills or []:
        (soft if is_soft_skill(s) else technical).append(s)
    return technical, soft
