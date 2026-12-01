import re
import unicodedata
import httpx
import time

def normalize(value):
    return ' '.join(re.findall(r'\w+', unicodedata.normalize('NFKC',value).casefold()))

class BookVerifier:
    def __init__(self, client=None):
        self.client=client or httpx.Client(timeout=12, headers={'User-Agent':'ConX-hackathon/1.0'})
        self.last_request=0.0

    def close(self):
        self.client.close()

    def verify(self,title,author):
        # Conservative exact normalized title (or catalog subtitle) and full author match.
        if not normalize(title) or not normalize(author):
            return None
        time.sleep(max(0,1.1-(time.monotonic()-self.last_request)))
        self.last_request=time.monotonic()
        r=self.client.get('https://openlibrary.org/search.json',params={
            'title':title,'author':author,'limit':10,
            'fields':'key,title,subtitle,author_name,first_publish_year'})
        r.raise_for_status()
        for book in r.json().get('docs',[]):
            key=book.get('key','')
            if not re.fullmatch(r'/works/OL\d+W',key):
                continue
            actual=book.get('title','')
            subtitle=book.get('subtitle') or ''
            authors=book.get('author_name') or []
            if normalize(title) not in {normalize(actual),normalize(actual+' '+subtitle)}:
                continue
            if normalize(author) not in {normalize(a) for a in authors}:
                continue
            return {'title':actual,'authors':authors,'first_publish_year':book.get('first_publish_year'),
                    'catalog_id':key,'url':'https://openlibrary.org'+key,'source':'Open Library',
                    'verification':'title_and_author_catalog_match'}
        return None
