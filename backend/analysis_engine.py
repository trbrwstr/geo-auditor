import re
from typing import List, Dict, Optional
from textblob import TextBlob


class GeoAnalyzer:
    def __init__(self, brand: str, competitors: List[str], keywords: List[str]):
        self.brand = brand.lower()
        self.competitors = [c.lower() for c in competitors]
        self.keywords = [k.lower() for k in keywords]

    def analyze_responses(self, responses: List[Dict]) -> Dict:
        brand_mentions = {source: 0 for source in self._get_sources(responses)}
        competitor_mentions = {comp: 0 for comp in self.competitors}
        sentiment_scores = {}
        visibility_scores = {}
        recommendation_scores = {}
        keyword_matches = {}
        model_breakdown = {}

        for resp in responses:
            source = resp.get("source", "unknown")
            text = resp.get("raw_response", "").lower()
            if not text or text.startswith("["):
                continue

            model_breakdown[source] = model_breakdown.get(source, 0) + 1

            # Brand mentions
            brand_count = text.count(self.brand)
            brand_mentions[source] = brand_mentions.get(source, 0) + brand_count

            # Competitor mentions
            for comp in self.competitors:
                comp_count = text.count(comp)
                competitor_mentions[comp] = competitor_mentions.get(comp, 0) + comp_count

            # Sentiment
            blob = TextBlob(text[:4000])
            polarity = blob.sentiment.polarity
            sentiment_scores[source] = (sentiment_scores.get(source, 0) + polarity) / 2 if source in sentiment_scores else polarity

            # Visibility (brand present in first 300 chars)
            first_chunk = text[:300]
            visibility_scores[source] = 1.0 if self.brand in first_chunk else 0.0

            # Recommendations
            rec_signals = ["recommend", "best choice", "top pick", "go with", "suggest", "choose"]
            rec_score = 0.0
            if self.brand in text:
                for signal in rec_signals:
                    idx = text.find(signal)
                    if idx != -1:
                        window = text[max(0, idx - 200): idx + 200]
                        if self.brand in window:
                            rec_score = max(rec_score, 0.5)
                            break
            recommendation_scores[source] = rec_score

            # Keyword matches
            for kw in self.keywords:
                if kw in text:
                    keyword_matches[kw] = keyword_matches.get(kw, 0) + 1

        # Normalize
        total_responses = len(responses) or 1
        avg_brand_mentions = sum(brand_mentions.values()) / total_responses
        avg_comp_mentions = sum(competitor_mentions.values()) / max(len(self.competitors), 1)

        overall = self._compute_overall(
            brand_mentions, competitor_mentions, sentiment_scores,
            visibility_scores, recommendation_scores, keyword_matches
        )

        return {
            "brand_mentions": brand_mentions,
            "competitor_mentions": competitor_mentions,
            "sentiment_scores": sentiment_scores,
            "visibility_scores": visibility_scores,
            "recommendation_scores": recommendation_scores,
            "keyword_matches": keyword_matches,
            "model_breakdown": model_breakdown,
            "actionable_insights": self._generate_insights(
                brand_mentions, competitor_mentions, sentiment_scores,
                visibility_scores, recommendation_scores, keyword_matches
            ),
            "overall_score": round(overall, 2),
        }

    def _get_sources(self, responses: List[Dict]) -> List[str]:
        sources = set()
        for r in responses:
            sources.add(r.get("source", "unknown"))
        return list(sources)

    def _compute_overall(
        self,
        brand_mentions: Dict, competitor_mentions: Dict,
        sentiment_scores: Dict, visibility_scores: Dict,
        recommendation_scores: Dict, keyword_matches: Dict
    ) -> float:
        total = sum(brand_mentions.values())
        comp_total = sum(competitor_mentions.values())
        mention_score = min(total * 5, 25)
        comp_score = max(0, 25 - min(comp_total * 3, 25))
        sent_score = min((sum(sentiment_scores.values()) / max(len(sentiment_scores), 1) + 1) * 12.5, 25)
        vis_score = min((sum(visibility_scores.values()) / max(len(visibility_scores), 1)) * 25, 25)
        rec_score = min((sum(recommendation_scores.values()) / max(len(recommendation_scores), 1)) * 15, 15)
        kw_score = min(len(keyword_matches) * 3, 10)
        return mention_score + comp_score + sent_score + vis_score + rec_score + kw_score

    def _generate_insights(
        self,
        brand_mentions: Dict, competitor_mentions: Dict,
        sentiment_scores: Dict, visibility_scores: Dict,
        recommendation_scores: Dict, keyword_matches: Dict
    ) -> List[str]:
        insights = []
        total_brand = sum(brand_mentions.values())
        total_comp = sum(competitor_mentions.values())

        if total_brand == 0:
            insights.append("Your brand is not mentioned in any AI-generated responses. This is a critical visibility gap.")
        elif total_brand < total_comp:
            insights.append("Competitors are mentioned more frequently than your brand in AI responses.")
        else:
            insights.append("Your brand receives more mentions than competitors across AI platforms.")

        if any(v < 0.2 for v in visibility_scores.values() if visibility_scores):
            low_vis = [s for s, v in visibility_scores.items() if v < 0.2]
            insights.append(f"Low early-mention visibility on: {', '.join(low_vis)}. Optimize content for featured snippets.")

        avg_sent = sum(sentiment_scores.values()) / max(len(sentiment_scores), 1)
        if avg_sent < 0:
            insights.append("Overall sentiment is negative. Address reputation issues and push positive content.")
        elif avg_sent < 0.3:
            insights.append("Sentiment is neutral. Consider launching case studies and positive PR campaigns.")
        else:
            insights.append("Strong positive sentiment detected across AI platforms.")

        if sum(recommendation_scores.values()) < 1:
            insights.append("Your brand is rarely recommended by AI models. Build more authoritative backlinks and expert citations.")

        if len(keyword_matches) < len(self.keywords):
            missing = [kw for kw in self.keywords if kw not in keyword_matches or keyword_matches[kw] < 1]
            insights.append(f"Keywords with low AI association: {', '.join(missing)}. Create targeted content around these terms.")

        comp_leader = max(competitor_mentions, key=competitor_mentions.get, default=None)
        if comp_leader and competitor_mentions.get(comp_leader, 0) > total_brand * 0.5:
            insights.append(f"'{comp_leader.title()}' is a dominant competitor in AI responses. Study their content strategy.")

        return insights
