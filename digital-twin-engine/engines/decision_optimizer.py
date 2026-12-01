from engines.capacity_planner import capacity_plan


def rank_scenarios(reports, risk_tolerance=0.05, max_capacity=None):
    if not reports:
        raise ValueError('No scenarios')
    if len({(r['response_metric'],r['data_source'],r['snapshot_at']) for r in reports}) != 1:
        raise ValueError('Use comparable reports on one snapshot')
    if not 0 < risk_tolerance <= 1 or (max_capacity is not None and max_capacity < 1):
        raise ValueError('Invalid constraints')
    choices=[]
    for i,r in enumerate(reports):
        row={'index':i,'title':r['scenario']['title'],'expected_responses':r['accepted']['mean'], 'feasible':True}
        if r['response_metric']=='registrations':
            current=r['capacity'] or max(1,r['population_size'])
            plan=capacity_plan(r,current,risk_tolerance)
            chosen=plan['recommended_capacity']
            if max_capacity is not None:
                chosen=min(chosen,max_capacity)
            plan=capacity_plan(r,chosen,risk_tolerance)
            row.update(capacity_plan=plan,expected_responses=plan['expected_registrations'],feasible=plan['capacity_risk']<risk_tolerance)
        choices.append(row)
    choices.sort(key=lambda x:(not x['feasible'],-x['expected_responses'],x['index']))
    return {'choices':choices,'recommended_index':next((x['index'] for x in choices if x['feasible']),None),
            'objective':'Rank feasible scenarios by expected accepted responses at their minimum risk-compliant capacity (or provided seat limit)',
            'limitations':'No costs, real-world validation or operational feasibility included'}
