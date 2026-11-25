"""
EIECS Dynamic Requirement Checker & Readiness Scoring Engine
Enhanced with:
- Section 7.1: Action Plan with Estimated Time & Cost
- Section 7.1: Alternative Career & Destination Suggestions
- Section 6.7: Weighted Candidate-to-Job Matchmaking
"""

from catalog.models import Country, JobCategory, CountryRequirement, JobRequirement
from recruitment.models import ApplicantDocument

class RequirementCheckerEngine:
    @staticmethod
    def _get_time_and_cost_estimates(req_name, rule_type):
        """Returns estimated time and financial cost for missing prerequisites in Ethiopia."""
        lower = req_name.lower()
        if 'passport' in lower or rule_type == 'PASSPORT':
            return {'time': '2 - 3 Weeks', 'cost': '2,000 - 5,000 ETB (ICS Official Fee)'}
        elif 'medical' in lower or 'gamca' in lower or rule_type == 'MEDICAL':
            return {'time': '3 - 5 Days', 'cost': '3,500 - 5,000 ETB (Authorized Clinic)'}
        elif 'police' in lower or 'fingerprint' in lower or rule_type == 'POLICE':
            return {'time': '2 - 4 Days', 'cost': '300 - 500 ETB (Federal Police Forensic)'}
        elif 'driving' in lower:
            return {'time': '3 - 6 Weeks', 'cost': '3,000 - 6,000 ETB (Transport Authority / TVET)'}
        elif 'tvet' in lower or 'coc' in lower or 'certificate' in lower:
            return {'time': '2 - 4 Weeks', 'cost': 'Free / MoLS Subsidized at Public TVET'}
        elif 'language' in lower or rule_type == 'LANGUAGE':
            return {'time': '1 - 2 Weeks', 'cost': 'Free Orientation Modules'}
        else:
            return {'time': '1 - 2 Weeks', 'cost': 'Minimal Administrative Cost'}

    @classmethod
    def evaluate(cls, job_seeker_profile, country_id, job_category_id, check_alternatives=True):
        country = Country.objects.get(id=country_id)
        job_category = JobCategory.objects.get(id=job_category_id)
        
        country_reqs = country.country_requirements.all()
        job_reqs = job_category.job_requirements.all()

        # Fetch verified documents belonging to this candidate
        verified_docs = {
            doc.doc_type: doc 
            for doc in ApplicantDocument.objects.filter(job_seeker=job_seeker_profile)
        }

        evaluated_items = []
        total_weight = 0.0
        completed_weight = 0.0
        hard_blocker_missing_count = 0

        # 1. Evaluate Country Requirements
        for req in country_reqs:
            item_status = 'MISSING'
            action_note = req.action_guidance
            total_weight += req.weight

            if req.rule_type == 'PASSPORT':
                if job_seeker_profile.passport_status == 'VALID':
                    item_status = 'COMPLETED'
                    action_note = f'Biometric passport verified: #{job_seeker_profile.passport_number}'
                elif job_seeker_profile.passport_status == 'EXPIRING_SOON':
                    item_status = 'PENDING'
                    action_note = 'Passport expires in < 6 months. Urgent renewal required at ICS office.'
                else:
                    item_status = 'MISSING'
                    action_note = 'Must obtain a new biometric passport from Immigration and Citizenship Service (ICS).'

            elif req.rule_type == 'AGE':
                if country.min_age <= job_seeker_profile.age <= country.max_age:
                    item_status = 'COMPLETED'
                    action_note = f'Age {job_seeker_profile.age} meets destination bracket ({country.min_age}-{country.max_age}).'
                else:
                    item_status = 'MISSING'
                    action_note = f'Candidate age ({job_seeker_profile.age}) is outside bilateral country agreement ({country.min_age}-{country.max_age}).'

            elif req.rule_type == 'MEDICAL':
                if 'MEDICAL_GAMCA' in verified_docs and verified_docs['MEDICAL_GAMCA'].status == 'VERIFIED':
                    item_status = 'COMPLETED'
                    action_note = 'GAMCA medical certificate approved and valid.'
                elif 'MEDICAL_GAMCA' in verified_docs and verified_docs['MEDICAL_GAMCA'].status == 'PENDING_AUDIT':
                    item_status = 'PENDING'
                    action_note = 'Medical certificate uploaded; undergoing clinical laboratory audit.'
                else:
                    item_status = 'MISSING'
                    action_note = 'Schedule GAMCA clinical screening at accredited hospital in Addis Ababa.'

            elif req.rule_type == 'POLICE':
                if 'POLICE_CLEARANCE' in verified_docs and verified_docs['POLICE_CLEARANCE'].status == 'VERIFIED':
                    item_status = 'COMPLETED'
                    action_note = 'Federal Police Commission criminal clearance verified.'
                else:
                    item_status = 'MISSING'
                    action_note = 'Request fingerprint clearance certificate from Ethiopian Federal Police.'

            elif req.rule_type == 'LANGUAGE':
                if 'English' in job_seeker_profile.languages or 'Arabic' in job_seeker_profile.languages:
                    item_status = 'COMPLETED'
                    action_note = f'Languages qualified: {job_seeker_profile.languages}'
                else:
                    item_status = 'MISSING'
                    action_note = 'Basic destination language orientation course recommended at TVET.'

            elif req.rule_type == 'CONTRACT':
                item_status = 'PENDING'
                action_note = 'Standard bilateral contract provided upon agency interview and selection.'

            else:
                item_status = 'COMPLETED'
                action_note = 'General prerequisite acknowledged.'

            if item_status == 'COMPLETED':
                completed_weight += req.weight
            elif item_status == 'MISSING' and req.is_mandatory:
                hard_blocker_missing_count += 1

            evaluated_items.append({
                'name': req.name,
                'source': f'Country ({country.name})',
                'rule_type': req.rule_type,
                'status': item_status,
                'is_mandatory': req.is_mandatory,
                'weight': req.weight,
                'action_guidance': action_note,
            })

        # 2. Evaluate Job Occupational Requirements
        for jreq in job_reqs:
            item_status = 'MISSING'
            action_note = jreq.action_guidance
            total_weight += jreq.weight

            lower_skill = jreq.skill_name.lower()

            if 'driving' in lower_skill:
                if 'DRIVING_LICENSE' in verified_docs and verified_docs['DRIVING_LICENSE'].status == 'VERIFIED':
                    item_status = 'COMPLETED'
                    action_note = 'Grade 3 Commercial / Auto Driving License verified.'
                else:
                    item_status = 'MISSING'
                    action_note = 'Obtain or renew Grade 3 commercial driving license from Transport Authority.'

            elif 'nurs' in lower_skill or 'medical' in lower_skill:
                if 'TVET_COC' in verified_docs and verified_docs['TVET_COC'].status == 'VERIFIED':
                    item_status = 'COMPLETED'
                    action_note = 'Nursing Board Certification / COC Level IV verified.'
                else:
                    item_status = 'MISSING'
                    action_note = 'Complete Ministry of Health occupational licensing board examination.'

            elif 'electr' in lower_skill or 'cook' in lower_skill or 'construct' in lower_skill or 'comput' in lower_skill:
                if 'TVET_COC' in verified_docs and verified_docs['TVET_COC'].status == 'VERIFIED':
                    item_status = 'COMPLETED'
                    action_note = 'TVET Level II-IV COC certificate verified.'
                elif job_seeker_profile.years_experience >= 1:
                    item_status = 'COMPLETED'
                    action_note = f'Experience confirmed ({job_seeker_profile.years_experience} years in field).'
                else:
                    item_status = 'MISSING'
                    action_note = 'Enroll in short-term TVET skill upgrade center.'

            else:
                if job_seeker_profile.years_experience >= 1:
                    item_status = 'COMPLETED'
                    action_note = 'Experience threshold satisfied.'
                else:
                    item_status = 'PENDING'
                    action_note = 'Basic occupational briefing required.'

            if item_status == 'COMPLETED':
                completed_weight += jreq.weight
            elif item_status == 'MISSING' and jreq.is_mandatory:
                hard_blocker_missing_count += 1

            evaluated_items.append({
                'name': jreq.skill_name,
                'source': f'Job ({job_category.title})',
                'rule_type': 'OCCUPATIONAL_SKILL',
                'status': item_status,
                'is_mandatory': jreq.is_mandatory,
                'weight': jreq.weight,
                'action_guidance': action_note,
            })

        # Calculate Readiness Score
        readiness_score = round((completed_weight / total_weight * 100), 1) if total_weight > 0 else 100.0
        can_apply = (hard_blocker_missing_count == 0 and readiness_score >= 70.0)

        # Build Action Plan roadmap with time & cost estimates
        action_plan = []
        for item in evaluated_items:
            if item['status'] in ['MISSING', 'PENDING']:
                est = cls._get_time_and_cost_estimates(item['name'], item.get('rule_type'))
                action_plan.append({
                    'item': item['name'],
                    'severity': 'Hard Blocker' if item['is_mandatory'] else 'Improvable Skill',
                    'action': item['action_guidance'],
                    'estimated_time': est['time'],
                    'estimated_cost': est['cost'],
                })

        # Section 7.1: Alternative Suggestions (Scan other occupations/countries candidate nearly qualifies for)
        alternatives = []
        if check_alternatives:
            other_cats = JobCategory.objects.exclude(id=job_category.id)[:4]
            for o_cat in other_cats:
                alt_res = cls.evaluate(job_seeker_profile, country.id, o_cat.id, check_alternatives=False)
                if alt_res['readiness_score'] >= 75.0 or alt_res['can_apply']:
                    alternatives.append({
                        'country_name': country.name,
                        'category_title': o_cat.title,
                        'category_id': o_cat.id,
                        'country_id': country.id,
                        'readiness_score': alt_res['readiness_score'],
                        'can_apply': alt_res['can_apply'],
                    })

        return {
            'country': {
                'id': country.id,
                'name': country.name,
                'code': country.code,
                'flag': country.flag_emoji,
                'embassy_contact': country.embassy_contact,
            },
            'job_category': {
                'id': job_category.id,
                'title': job_category.title,
                'icon': job_category.icon,
            },
            'readiness_score': readiness_score,
            'can_apply': can_apply,
            'hard_blocker_missing_count': hard_blocker_missing_count,
            'evaluated_items': evaluated_items,
            'action_plan': action_plan,
            'alternatives': alternatives,
        }

    @staticmethod
    def calculate_match_score(job_seeker_profile, job_vacancy):
        """
        Section 6.7: Weighted Matchmaking Algorithm
        - Hard Skills & Licenses: 40%
        - Document & Legal Readiness: 30%
        - Work Experience: 20%
        - Language & Education: 10%
        """
        score = 0.0

        # 1. Experience Match (20%)
        exp = job_seeker_profile.years_experience
        if exp >= 4:
            score += 20.0
        elif exp >= 2:
            score += 15.0
        elif exp >= 1:
            score += 10.0
        else:
            score += 5.0

        # 2. Document & Legal Readiness (30%)
        if job_seeker_profile.passport_status == 'VALID':
            score += 15.0
        elif job_seeker_profile.passport_status == 'EXPIRING_SOON':
            score += 8.0

        # Verified documents check
        docs = ApplicantDocument.objects.filter(job_seeker=job_seeker_profile, status='VERIFIED')
        doc_types = [d.doc_type for d in docs]
        if 'MEDICAL_GAMCA' in doc_types:
            score += 10.0
        if 'POLICE_CLEARANCE' in doc_types:
            score += 5.0

        # 3. Hard Occupational Match (40%)
        lower_title = job_vacancy.category.title.lower()
        if 'driver' in lower_title and 'DRIVING_LICENSE' in doc_types:
            score += 40.0
        elif ('nurse' in lower_title or 'health' in lower_title) and 'TVET_COC' in doc_types:
            score += 40.0
        elif ('electric' in lower_title or 'cook' in lower_title) and 'TVET_COC' in doc_types:
            score += 40.0
        else:
            score += 25.0

        # 4. Language & Education Fit (10%)
        if 'English' in job_seeker_profile.languages or 'Arabic' in job_seeker_profile.languages:
            score += 5.0
        if job_seeker_profile.education_level in ['TVET_CERTIFICATE', 'DIPLOMA', 'BACHELORS', 'MASTERS_ABOVE']:
            score += 5.0

        return min(round(score, 1), 100.0)
