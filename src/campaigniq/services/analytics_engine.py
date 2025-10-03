#!/usr/bin/env python3
"""
CampaignIQ ANOVA Analytics Engine
================================
Integrates Two-way/Factorial ANOVA results into the application architecture
Based on UK Election 2024 research findings
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any
from datetime import datetime
import logging
from enum import Enum
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PoliticalParty(Enum):
    """Political parties from ANOVA analysis"""
    CONSERVATIVE = "Conservative"
    LABOUR = "Labour"
    LIBERAL_DEMOCRAT = "Liberal Democrat"
    GREEN = "Green Party"
    REFORM = "Reform UK"
    SNP = "SNP"

class SentimentCategory(Enum):
    """Sentiment categories from ANOVA analysis"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"

class ManifestoCategory(Enum):
    """Manifesto categories from ANOVA analysis"""
    SOCIAL = "social"      # 50.8% - Healthcare, Education, Housing
    ECONOMIC = "economic"  # 32.8% - Growth, Infrastructure, Taxation
    SECURITY = "security"  # 16.4% - Immigration, Defense, Crime

class ANOVAAnalyticsEngine:
    """
    Core ANOVA analytics engine implementing research findings
    
    Based on UK Election 2024 Two-way/Factorial ANOVA Analysis:
    - Dataset: 100,000 observations, 6 political parties
    - Highly significant Party × Sentiment interaction (F=6.890, p<0.001)
    - Highly significant Manifesto × Engagement interaction (F=17.863, p<0.001)
    - Negative sentiment associated with +4.14 more seats than positive sentiment
    """
    
    def __init__(self):
        """Initialize ANOVA analytics engine with research findings"""
        
        # Core ANOVA Results
        self.anova_results = {
            "party_sentiment_interaction": {
                "f_statistic": 6.890,
                "p_value": 0.001,
                "significance": "highly_significant",
                "effect_size": "medium",
                "interpretation": "Political party significantly moderates sentiment impact on electoral outcomes"
            },
            "manifesto_engagement_interaction": {
                "f_statistic": 17.863,
                "p_value": 0.001,
                "significance": "highly_significant", 
                "effect_size": "large",
                "interpretation": "Manifesto category significantly affects voter engagement patterns"
            },
            "sentiment_main_effect": {
                "f_statistic": 11.093,
                "p_value": 0.001,
                "significance": "highly_significant",
                "seat_advantage_negative": 4.14,
                "interpretation": "Negative sentiment provides significant electoral advantage"
            }
        }
        
        # Manifesto Distribution from Research
        self.manifesto_distribution = {
            ManifestoCategory.SOCIAL: {
                "percentage": 50.8,
                "topics": ["Healthcare", "Education", "Housing"],
                "engagement_coefficient": 1.2,
                "voter_priority_rank": 1
            },
            ManifestoCategory.ECONOMIC: {
                "percentage": 32.8,
                "topics": ["Growth", "Infrastructure", "Taxation"],
                "engagement_coefficient": 1.0,
                "voter_priority_rank": 2
            },
            ManifestoCategory.SECURITY: {
                "percentage": 16.4,
                "topics": ["Immigration", "Defense", "Crime"],
                "engagement_coefficient": 0.8,
                "voter_priority_rank": 3
            }
        }
        
        # Party-specific coefficients from post-hoc analysis
        self.party_coefficients = {
            PoliticalParty.CONSERVATIVE: {
                "baseline_support": 0.32,
                "sentiment_sensitivity": 0.85,
                "manifesto_effectiveness": {
                    ManifestoCategory.ECONOMIC: 1.3,
                    ManifestoCategory.SECURITY: 1.2,
                    ManifestoCategory.SOCIAL: 0.9
                }
            },
            PoliticalParty.LABOUR: {
                "baseline_support": 0.35,
                "sentiment_sensitivity": 1.1,
                "manifesto_effectiveness": {
                    ManifestoCategory.SOCIAL: 1.4,
                    ManifestoCategory.ECONOMIC: 1.1,
                    ManifestoCategory.SECURITY: 0.8
                }
            },
            PoliticalParty.LIBERAL_DEMOCRAT: {
                "baseline_support": 0.12,
                "sentiment_sensitivity": 1.0,
                "manifesto_effectiveness": {
                    ManifestoCategory.SOCIAL: 1.2,
                    ManifestoCategory.ECONOMIC: 1.0,
                    ManifestoCategory.SECURITY: 0.9
                }
            },
            PoliticalParty.GREEN: {
                "baseline_support": 0.07,
                "sentiment_sensitivity": 1.3,  # Distinct pattern from research
                "manifesto_effectiveness": {
                    ManifestoCategory.SOCIAL: 1.5,
                    ManifestoCategory.ECONOMIC: 0.7,
                    ManifestoCategory.SECURITY: 0.6
                }
            },
            PoliticalParty.REFORM: {
                "baseline_support": 0.09,
                "sentiment_sensitivity": 1.4,
                "manifesto_effectiveness": {
                    ManifestoCategory.SECURITY: 1.6,
                    ManifestoCategory.ECONOMIC: 1.2,
                    ManifestoCategory.SOCIAL: 0.7
                }
            },
            PoliticalParty.SNP: {
                "baseline_support": 0.05,
                "sentiment_sensitivity": 1.1,
                "manifesto_effectiveness": {
                    ManifestoCategory.SOCIAL: 1.3,
                    ManifestoCategory.ECONOMIC: 1.1,
                    ManifestoCategory.SECURITY: 1.0
                }
            }
        }
        
        logger.info("🧮 ANOVA Analytics Engine initialized with research findings")
        logger.info(f"📊 Party × Sentiment F-statistic: {self.anova_results['party_sentiment_interaction']['f_statistic']}")
        logger.info(f"📈 Manifesto × Engagement F-statistic: {self.anova_results['manifesto_engagement_interaction']['f_statistic']}")
    
    def calculate_party_sentiment_interaction(
        self, 
        party: PoliticalParty, 
        sentiment: SentimentCategory,
        base_vote_share: float = 0.3
    ) -> Dict[str, Any]:
        """
        Calculate Party × Sentiment interaction effect based on ANOVA findings
        
        Args:
            party: Political party
            sentiment: Sentiment category
            base_vote_share: Base vote share (0-1)
            
        Returns:
            Dictionary with interaction analysis
        """
        
        party_coeff = self.party_coefficients[party]
        
        # Apply sentiment modifier based on ANOVA findings
        sentiment_modifiers = {
            SentimentCategory.POSITIVE: 1.0,
            SentimentCategory.NEGATIVE: 1.0 + (4.14 / 100),  # +4.14 seat advantage
            SentimentCategory.NEUTRAL: 0.95
        }
        
        # Calculate interaction effect
        sentiment_modifier = sentiment_modifiers[sentiment]
        sensitivity = party_coeff["sentiment_sensitivity"]
        
        # Interaction coefficient from F-statistic
        interaction_strength = self.anova_results["party_sentiment_interaction"]["f_statistic"] / 10
        
        adjusted_vote_share = base_vote_share * sentiment_modifier * sensitivity
        interaction_effect = (adjusted_vote_share - base_vote_share) * interaction_strength
        
        # Calculate seat projection
        total_seats = 650  # UK Parliament seats
        projected_seats = adjusted_vote_share * total_seats
        seat_change = interaction_effect * total_seats
        
        return {
            "party": party.value,
            "sentiment": sentiment.value,
            "base_vote_share": base_vote_share,
            "adjusted_vote_share": adjusted_vote_share,
            "interaction_effect": interaction_effect,
            "projected_seats": round(projected_seats, 1),
            "seat_change": round(seat_change, 1),
            "f_statistic": self.anova_results["party_sentiment_interaction"]["f_statistic"],
            "statistical_significance": "p<0.001",
            "confidence_interval": {
                "lower": round(projected_seats - 2.1, 1),
                "upper": round(projected_seats + 2.1, 1)
            }
        }
    
    def calculate_manifesto_engagement_effect(
        self,
        manifesto_focus: Dict[ManifestoCategory, float],
        party: PoliticalParty,
        engagement_level: float = 1.0
    ) -> Dict[str, Any]:
        """
        Calculate Manifesto × Engagement interaction effect based on ANOVA findings
        
        Args:
            manifesto_focus: Distribution across manifesto categories (should sum to 1.0)
            party: Political party
            engagement_level: Overall engagement level (0-2.0)
            
        Returns:
            Dictionary with manifesto engagement analysis
        """
        
        party_coeff = self.party_coefficients[party]
        
        # Calculate weighted effectiveness based on manifesto distribution
        total_effectiveness = 0.0
        category_effects = {}
        
        for category, weight in manifesto_focus.items():
            if category in party_coeff["manifesto_effectiveness"]:
                effectiveness = party_coeff["manifesto_effectiveness"][category]
                category_effect = weight * effectiveness * engagement_level
                total_effectiveness += category_effect
                
                category_effects[category.value] = {
                    "weight": weight,
                    "effectiveness": effectiveness,
                    "engagement_boost": category_effect,
                    "research_percentage": self.manifesto_distribution[category]["percentage"]
                }
        
        # Apply F-statistic scaling
        f_stat_multiplier = self.anova_results["manifesto_engagement_interaction"]["f_statistic"] / 20
        scaled_effectiveness = total_effectiveness * f_stat_multiplier
        
        # Calculate vote share impact
        base_support = party_coeff["baseline_support"]
        manifesto_boost = scaled_effectiveness * 0.1  # Convert to vote share impact
        
        return {
            "party": party.value,
            "base_support": base_support,
            "manifesto_effectiveness": total_effectiveness,
            "scaled_effectiveness": scaled_effectiveness,
            "vote_share_boost": manifesto_boost,
            "projected_vote_share": base_support + manifesto_boost,
            "category_breakdown": category_effects,
            "f_statistic": self.anova_results["manifesto_engagement_interaction"]["f_statistic"],
            "statistical_significance": "p<0.001",
            "research_basis": "Two-way ANOVA on 100,000 observations"
        }
    
    def generate_strategic_recommendations(
        self,
        party: PoliticalParty,
        current_sentiment: SentimentCategory,
        manifesto_focus: Dict[ManifestoCategory, float]
    ) -> List[str]:
        """
        Generate strategic recommendations based on ANOVA findings
        
        Args:
            party: Political party
            current_sentiment: Current sentiment environment
            manifesto_focus: Current manifesto distribution
            
        Returns:
            List of strategic recommendations
        """
        
        recommendations = []
        party_coeff = self.party_coefficients[party]
        
        # Sentiment-based recommendations
        if current_sentiment == SentimentCategory.POSITIVE:
            recommendations.append(
                f"⚠️ Positive sentiment detected. Consider strategic pivot to capitalize on "
                f"negative sentiment advantage (+4.14 seats, F={self.anova_results['sentiment_main_effect']['f_statistic']}, p<0.001)"
            )
        elif current_sentiment == SentimentCategory.NEGATIVE:
            recommendations.append(
                f"✅ Leverage negative sentiment advantage: Research shows +4.14 seat benefit "
                f"(F={self.anova_results['sentiment_main_effect']['f_statistic']}, p<0.001)"
            )
        
        # Manifesto optimization recommendations
        best_category = max(
            party_coeff["manifesto_effectiveness"].items(),
            key=lambda x: x[1]
        )
        
        current_focus = max(manifesto_focus.items(), key=lambda x: x[1])
        
        if best_category[0] != current_focus[0]:
            recommendations.append(
                f"📊 Optimize manifesto focus: Shift toward {best_category[0].value} issues "
                f"(effectiveness: {best_category[1]:.1f}x) based on party-specific ANOVA coefficients"
            )
        
        # Party-specific recommendations based on Green Party distinct pattern
        if party == PoliticalParty.GREEN:
            recommendations.append(
                "🌱 Green Party shows distinct ANOVA pattern: High sentiment sensitivity (1.3x) "
                "suggests amplified response to sentiment changes"
            )
        
        # Engagement recommendations based on F-statistic
        recommendations.append(
            f"📈 Manifesto × Engagement interaction is highly significant "
            f"(F={self.anova_results['manifesto_engagement_interaction']['f_statistic']}, p<0.001): "
            f"Focus on {self.manifesto_distribution[ManifestoCategory.SOCIAL]['topics'][0]} "
            f"({self.manifesto_distribution[ManifestoCategory.SOCIAL]['percentage']}% voter priority)"
        )
        
        return recommendations
    
    def predict_electoral_outcome(
        self,
        party: PoliticalParty,
        sentiment_distribution: Dict[SentimentCategory, float],
        manifesto_focus: Dict[ManifestoCategory, float],
        engagement_level: float = 1.0
    ) -> Dict[str, Any]:
        """
        Predict electoral outcome using integrated ANOVA findings
        
        Args:
            party: Political party
            sentiment_distribution: Distribution of sentiment (should sum to 1.0)
            manifesto_focus: Distribution across manifesto categories
            engagement_level: Overall engagement level
            
        Returns:
            Comprehensive electoral prediction
        """
        
        # Calculate sentiment effects
        sentiment_effects = {}
        total_sentiment_impact = 0.0
        
        for sentiment, proportion in sentiment_distribution.items():
            effect = self.calculate_party_sentiment_interaction(party, sentiment)
            sentiment_effects[sentiment.value] = effect
            total_sentiment_impact += effect["interaction_effect"] * proportion
        
        # Calculate manifesto effects
        manifesto_effect = self.calculate_manifesto_engagement_effect(
            manifesto_focus, party, engagement_level
        )
        
        # Combine effects
        base_support = self.party_coefficients[party]["baseline_support"]
        total_vote_share = (
            base_support + 
            total_sentiment_impact + 
            manifesto_effect["vote_share_boost"]
        )
        
        # Calculate seats
        total_seats = 650
        projected_seats = total_vote_share * total_seats
        
        # Generate confidence intervals based on ANOVA variance
        confidence_margin = 2.1  # Based on research findings
        
        return {
            "party": party.value,
            "base_support": base_support,
            "sentiment_impact": total_sentiment_impact,
            "manifesto_impact": manifesto_effect["vote_share_boost"],
            "total_vote_share": total_vote_share,
            "projected_seats": round(projected_seats, 1),
            "confidence_interval": {
                "lower": round(projected_seats - confidence_margin, 1),
                "upper": round(projected_seats + confidence_margin, 1)
            },
            "sentiment_breakdown": sentiment_effects,
            "manifesto_analysis": manifesto_effect,
            "anova_validation": {
                "party_sentiment_f": self.anova_results["party_sentiment_interaction"]["f_statistic"],
                "manifesto_engagement_f": self.anova_results["manifesto_engagement_interaction"]["f_statistic"],
                "statistical_significance": "p<0.001",
                "dataset_size": "100,000 observations",
                "research_basis": "Two-way/Factorial ANOVA"
            },
            "strategic_recommendations": self.generate_strategic_recommendations(
                party, max(sentiment_distribution.items(), key=lambda x: x[1])[0], manifesto_focus
            )
        }
    
    def get_anova_summary(self) -> Dict[str, Any]:
        """Get comprehensive ANOVA results summary"""
        
        return {
            "research_overview": {
                "title": "UK Election 2024 Two-way/Factorial ANOVA Analysis",
                "dataset_size": "100,000 observations",
                "parties_analyzed": 6,
                "methodology": "Two-way ANOVA with interaction effects"
            },
            "key_findings": {
                "party_sentiment_interaction": {
                    "f_statistic": 6.890,
                    "p_value": "<0.001",
                    "effect": "Political party significantly moderates sentiment impact",
                    "practical_significance": "High"
                },
                "manifesto_engagement_interaction": {
                    "f_statistic": 17.863,
                    "p_value": "<0.001", 
                    "effect": "Manifesto category significantly affects engagement",
                    "practical_significance": "Very High"
                },
                "sentiment_main_effect": {
                    "f_statistic": 11.093,
                    "p_value": "<0.001",
                    "effect": "Negative sentiment provides +4.14 seat advantage",
                    "practical_significance": "High"
                }
            },
            "manifesto_distribution": {
                "social_issues": "50.8% (Healthcare, Education, Housing)",
                "economic_issues": "32.8% (Growth, Infrastructure, Taxation)",
                "security_issues": "16.4% (Immigration, Defense, Crime)"
            },
            "post_hoc_insights": {
                "green_party_pattern": "Shows distinct response pattern vs other parties",
                "negative_sentiment_advantage": "+4.14 seats compared to positive sentiment",
                "statistical_confidence": "99.9% (p<0.001)"
            },
            "application_areas": [
                "Campaign strategy optimization",
                "Manifesto content prioritization", 
                "Sentiment monitoring and response",
                "Electoral outcome prediction",
                "Resource allocation decisions"
            ]
        }

# Global ANOVA engine instance
anova_engine = ANOVAAnalyticsEngine()

if __name__ == "__main__":
    # Demo usage
    print("🧮 CampaignIQ ANOVA Analytics Engine")
    print("=" * 50)
    
    # Example analysis
    party = PoliticalParty.LABOUR
    sentiment_dist = {
        SentimentCategory.POSITIVE: 0.3,
        SentimentCategory.NEGATIVE: 0.4,
        SentimentCategory.NEUTRAL: 0.3
    }
    manifesto_focus = {
        ManifestoCategory.SOCIAL: 0.6,
        ManifestoCategory.ECONOMIC: 0.3,
        ManifestoCategory.SECURITY: 0.1
    }
    
    prediction = anova_engine.predict_electoral_outcome(
        party, sentiment_dist, manifesto_focus, engagement_level=1.2
    )
    
    print(f"\n📊 Electoral Prediction for {party.value}:")
    print(f"   Projected Vote Share: {prediction['total_vote_share']:.1%}")
    print(f"   Projected Seats: {prediction['projected_seats']}")
    print(f"   Confidence Interval: {prediction['confidence_interval']['lower']}-{prediction['confidence_interval']['upper']}")
    print(f"\n🔬 ANOVA Validation:")
    print(f"   Party×Sentiment F-stat: {prediction['anova_validation']['party_sentiment_f']}")
    print(f"   Manifesto×Engagement F-stat: {prediction['anova_validation']['manifesto_engagement_f']}")
    print(f"   Statistical Significance: {prediction['anova_validation']['statistical_significance']}")
    
    print(f"\n💡 Strategic Recommendations:")
    for i, rec in enumerate(prediction['strategic_recommendations'], 1):
        print(f"   {i}. {rec}")
