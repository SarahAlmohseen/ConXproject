from collections import defaultdict
from engines.interest_forecasting import forecast
from engines.strategic_topic_ranker import rank_topics

class PredictiveService:
    def __init__(self, client=None):
        if client is None:
            from services.supabase_client import supabase
            client=supabase
        self.client=client

    def capture(self, source):
        return self.client.rpc('capture_interest_snapshot',{'p_source':source}).execute().data

    def analyze(self, source='synthetic', horizon_weeks=4, limit=10, days=180):
        capture=self.capture(source)
        rows=self.client.rpc('get_interest_history',{'p_source':source,'p_days':days}).execute().data
        groups=defaultdict(list)
        for row in rows:
            if row['source']!=source:
                raise ValueError('Unexpected source')
            groups[row['topic_id']].append(row)
        topics=[]
        for tid,series in groups.items():
            series.sort(key=lambda r:r['snapshot_day'])
            last=series[-1]
            # Never recommend a suppressed or missing current topic from stale history.
            if last['snapshot_day']!=capture['snapshot_day']:
                continue
            result=forecast(series,horizon_weeks)
            topics.append({'topic_id':tid,'topic_name':last['topic_name'],'interested_members':last['interested_members'],'population_size':last['population_size'],'goal_rate':float(last['goal_rate']),'skill_rate':float(last['skill_rate']),'event_supply':last['event_supply'],'book_supply':last['book_supply'],'history':[{'date':r['snapshot_day'],'mean_interest':float(r['mean_interest']),'population_size':r['population_size'],'origin':r['origin']} for r in series],**result})
        topics.sort(key=lambda t:(-t['current_interest'],t['topic_id']))
        return {'data_source':source,'capture':capture,'horizon_weeks':horizon_weeks,'model_version':'interest-trend-1.0','topics':topics,'emerging_topics':sorted([t for t in topics if t['direction']=='rising' and t['interested_members']>=5],key=lambda t:-t['weekly_change_points'])[:limit],'event_topic_priorities':rank_topics(topics,'event',limit),'book_topic_priorities':rank_topics(topics,'book',limit),'limitations':['Mean interest includes zero for eligible members without a recorded interest; not a percentage of members interested.','Changing cohort and consent may affect trends.','Synthetic historical trajectories are illustrative, not actual behavioral observations.','Forecast uses simple trend or persistence selected by rolling backtest; no calibrated prediction interval.','Priority score is a heuristic, not registration or book-save probability.','Supply counts do not measure service quality or capacity.']}
