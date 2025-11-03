"""Instagram content planning and idea generation."""

from typing import List, Dict, Any
from datetime import datetime
from src.config import config


class ContentIdea:
    """Represents an Instagram content idea."""

    def __init__(
        self,
        theme: str,
        title: str,
        description: str,
        caption: str,
        hashtags: List[str],
        best_time: str = None,
        call_to_action: str = None
    ):
        self.theme = theme
        self.title = title
        self.description = description
        self.caption = caption
        self.hashtags = hashtags
        self.best_time = best_time or "18:00-20:00"
        self.call_to_action = call_to_action or "Speichere diesen Post! 💾"

    def format_post(self) -> str:
        """Format as ready-to-post content."""
        hashtag_str = " ".join([f"#{tag}" for tag in self.hashtags])
        
        return f"""
📱 INSTAGRAM POST IDEA
Theme: {self.theme}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📝 CAPTION:
{self.caption}

{hashtag_str}

{self.call_to_action}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏰ Best Time: {self.best_time}
💡 Idea: {self.description}
"""


class ContentPlanner:
    """Content planning assistant for Instagram."""

    def __init__(self):
        """Initialize content planner."""
        self.username = config.INSTAGRAM_USERNAME if hasattr(config, 'INSTAGRAM_USERNAME') else "haus_momster"
        self.themes = config.CONTENT_THEMES

    def generate_ideas(self, theme: str = None, count: int = 3) -> List[ContentIdea]:
        """Generate content ideas.

        Args:
            theme: Specific theme to focus on (optional)
            count: Number of ideas to generate

        Returns:
            List of ContentIdea objects
        """
        ideas = []

        # Content templates for haus_momster (house renovation/family content)
        templates = {
            "Hausumbau & Renovierung": [
                {
                    "title": "Renovierungsupdate",
                    "description": "Zeige den aktuellen Fortschritt deines Projekts",
                    "caption": "🏡 So sieht es bei uns aktuell aus! \n\nWir sind mitten in der Renovierung und es geht voran. Was meint ihr zu [Detail]?\n\nMehr Updates folgen! 👷‍♀️",
                    "hashtags": ["hausumbau", "renovierung", "hausbau2025", "eigenheim", "renovation", "hausrenovierung"],
                    "cta": "Folge für mehr Updates! 📸"
                },
                {
                    "title": "Material-Tipp",
                    "description": "Teile deine Erfahrung mit Baumaterialien",
                    "caption": "💡 Mein Tipp für euer Projekt:\n\n[Material/Produkt] hat sich bei uns bewährt! \n\nQualität: ⭐⭐⭐⭐⭐\nPreis-Leistung: Top!\n\nHabt ihr Erfahrung damit?",
                    "hashtags": ["bautipp", "renovierungstipp", "hausbau", "heimwerken", "diy"],
                    "cta": "Speichern für später! 🔖"
                },
            ],
            "Vorher-Nachher": [
                {
                    "title": "Transformation",
                    "description": "Zeige beeindruckende Vorher-Nachher Bilder",
                    "caption": "😱➡️😍 Diese Transformation!\n\nVorher: [Zustand]\nNachher: [Ergebnis]\n\nZeit: [Dauer]\nBudget: [ca. Kosten]\n\nWas sagt ihr? 🤩",
                    "hashtags": ["vorhernachher", "transformation", "renovation", "homestyling", "interior"],
                    "cta": "Swipe für mehr! ➡️"
                },
            ],
            "DIY Projekte": [
                {
                    "title": "DIY Tutorial",
                    "description": "Zeige ein einfaches DIY-Projekt Schritt für Schritt",
                    "caption": "🛠 DIY: [Projekt Name]\n\nDas brauchst du:\n✓ [Material 1]\n✓ [Material 2]\n✓ [Material 3]\n\nZeit: ca. [Minuten]\nSchwierigkeit: [Level]\n\nSchritt für Schritt in den Slides! 👉",
                    "hashtags": ["diy", "selbermachen", "heimwerken", "diyproject", "doityourself"],
                    "cta": "Speichere die Anleitung! 💾"
                },
            ],
            "Familienalltag": [
                {
                    "title": "Einblick",
                    "description": "Teile authentische Momente aus eurem Alltag",
                    "caption": "👨‍👩‍👧‍👦 Unser Alltag zwischen Baustelle und Familie\n\nWenn die Kinder 'mithelfen' wollen... 😅\n\nKennst du das auch? 💭",
                    "hashtags": ["familienalltag", "family", "lebenmitkindern", "elternleben", "familie"],
                    "cta": "Markiere jemanden, der das kennt! 👇"
                },
            ],
            "Design Inspiration": [
                {
                    "title": "Design-Idee",
                    "description": "Zeige inspirierende Design-Elemente",
                    "caption": "✨ Design-Inspiration\n\n[Beschreibung des Designs]\n\nStyle: [modern/industrial/skandinavisch]\nFarben: [Palette]\n\nWas meint ihr? Yay or Nay? 🤔",
                    "hashtags": ["interiordesign", "homedesign", "interior", "wohnideen", "einrichtung"],
                    "cta": "Speichere für Inspiration! ✨"
                },
            ],
            "Handwerk & Tipps": [
                {
                    "title": "Profi-Tipp",
                    "description": "Teile einen wertvollen Handwerker-Tipp",
                    "caption": "💡 TIPP: [Titel]\n\nDas hätte ich gerne früher gewusst:\n\n[Tipp-Beschreibung]\n\nHat dir das geholfen? 🙌",
                    "hashtags": ["handwerkertipp", "renovierungstipp", "haustipp", "heimwerken", "lifehack"],
                    "cta": "Teile mit Freunden! 📤"
                },
            ],
        }

        # Select theme
        selected_theme = theme if theme and theme in templates else list(templates.keys())[0]
        
        # Get templates for theme
        theme_templates = templates.get(selected_theme, templates[list(templates.keys())[0]])

        # Generate ideas
        for template in theme_templates[:count]:
            idea = ContentIdea(
                theme=selected_theme,
                title=template["title"],
                description=template["description"],
                caption=template["caption"],
                hashtags=template["hashtags"],
                call_to_action=template.get("cta", "Speichere diesen Post! 💾")
            )
            ideas.append(idea)

        return ideas

    def get_posting_schedule(self) -> Dict[str, str]:
        """Get recommended posting times.

        Returns:
            Dict with day and recommended time
        """
        return {
            "Monday": "18:00-20:00 (Nach Arbeit)",
            "Tuesday": "12:00-13:00 (Mittagspause) oder 19:00-21:00",
            "Wednesday": "18:00-20:00",
            "Thursday": "12:00-13:00 oder 19:00-21:00",
            "Friday": "17:00-19:00 (Wochenende startet)",
            "Saturday": "10:00-12:00 (Vormittag) oder 20:00-22:00",
            "Sunday": "10:00-12:00 oder 19:00-21:00"
        }

    def get_hashtag_sets(self) -> Dict[str, List[str]]:
        """Get curated hashtag sets for different purposes.

        Returns:
            Dict with hashtag set names and lists
        """
        return {
            "Haus & Renovierung": [
                "hausumbau", "renovierung", "hausbau", "eigenheim", "renovation",
                "hausrenovierung", "altbau", "modernisierung", "sanierung", "umbau"
            ],
            "DIY & Handwerk": [
                "diy", "selbermachen", "heimwerken", "doityourself", "diyproject",
                "handwerk", "basteln", "werkeln", "selbstgemacht", "handmade"
            ],
            "Interior & Design": [
                "interior", "interiordesign", "homedesign", "homedecor", "wohnideen",
                "einrichtung", "interiorstyling", "homestyling", "wohnen", "interior4all"
            ],
            "Familie": [
                "familie", "family", "familienalltag", "lebenmitkindern", "elternleben",
                "familienleben", "familytime", "eltern", "kinder", "familienzeit"
            ],
            "Lokal (Hannover)": [
                "hannover", "hannoverliebe", "hannovercity", "hannover96", "niedersachsen",
                "meineheimat", "regional", "lokal", "heimat"
            ]
        }


def generate_content_ideas_cli(theme: str = None, count: int = 3):
    """CLI function to generate and display content ideas.

    Args:
        theme: Specific theme
        count: Number of ideas
    """
    planner = ContentPlanner()
    
    print(f"\n🎨 Instagram Content Ideas for @{planner.username}\n")
    print("=" * 60)
    
    if theme:
        print(f"Theme: {theme}\n")
    else:
        print(f"Themes available: {', '.join(planner.themes)}\n")
    
    ideas = planner.generate_ideas(theme=theme, count=count)
    
    for i, idea in enumerate(ideas, 1):
        print(f"\n{'─' * 60}")
        print(f"IDEA #{i}: {idea.title}")
        print(f"{'─' * 60}")
        print(idea.format_post())
    
    print(f"\n{'═' * 60}")
    print("\n📅 BEST POSTING TIMES:")
    schedule = planner.get_posting_schedule()
    for day, time in schedule.items():
        print(f"   {day}: {time}")
    
    print(f"\n{'═' * 60}")
    print("\n#️⃣  HASHTAG SETS:")
    hashtag_sets = planner.get_hashtag_sets()
    for set_name, tags in hashtag_sets.items():
        print(f"\n   {set_name}:")
        print(f"   {' '.join(['#' + tag for tag in tags[:10]])}")


