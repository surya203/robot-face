import pygame
import math
import random
from enum import Enum

# Initialize Pygame
pygame.init()

# Display settings (5-inch HDMI display is typically 800x480)
WIDTH, HEIGHT = 800, 480
FPS = 60

# Colors - Cute palette
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (100, 200, 255)
LIGHT_BLUE = (173, 216, 230)
PINK = (255, 182, 193)
DEEP_PINK = (255, 105, 180)
ROSE_PINK = (255, 192, 203)
GRAY = (200, 200, 200)
LIGHT_GRAY = (240, 240, 240)
YELLOW = (255, 255, 100)
ORANGE = (255, 165, 0)
RED = (255, 100, 100)
GREEN = (144, 238, 144)
PURPLE = (221, 160, 221)
PEACH = (255, 218, 185)
CREAM = (255, 253, 208)

class EyeState(Enum):
    NORMAL = "normal"
    CLOSED = "closed"
    SMALL = "small"
    RAISED = "raised"
    OVAL = "oval"
    FAR = "far"
    WINK_LEFT = "wink_left"
    WINK_RIGHT = "wink_right"
    HEART = "heart"
    STAR = "star"

class Viseme(Enum):
    """Lip shapes for phoneme-based lip sync"""
    SILENCE = "silence"      # Closed/neutral
    A = "a"                  # Ah (father, car)
    E = "e"                  # Eh (bed, red)
    I = "i"                  # Ee (see, me)
    O = "o"                  # Oh (go, no)
    U = "u"                  # Oo (you, blue)
    MBP = "mbp"              # M, B, P (lips together)
    FV = "fv"                # F, V (teeth on lip)
    TH = "th"                # Th (tongue between teeth)
    TD = "td"                # T, D (tongue tip)
    KG = "kg"                # K, G (back of tongue)
    NNG = "nng"              # N, NG (tongue up)
    L = "l"                  # L (tongue tip up)
    R = "r"                  # R (rounded)
    WQ = "wq"                # W, Q (puckered)
    SZ = "sz"                # S, Z (teeth together)
    CHSH = "chsh"            # CH, SH (puckered forward)
    OPEN = "open"            # Wide open

class RobotFace:
    def __init__(self, screen):
        self.screen = screen
        self.width = WIDTH
        self.height = HEIGHT
        
        # Face features toggle
        self.has_blue_eyes = False
        self.has_cheeks = False
        self.has_ears = False
        self.has_eyebrows = False
        self.has_eyelids = False
        self.has_hair = False
        self.has_iris = True
        self.has_mouth = True
        self.has_pupils = True
        self.has_nose = False
        self.white_face = False
        self.has_glow = True
        
        # Eye states
        self.eye_state = EyeState.NORMAL
        self.blink_timer = 0
        self.blink_duration = 10
        self.auto_blink = True
        
        # Animation variables
        self.eye_offset_x = 0
        self.eye_offset_y = 0
        self.pupil_x = 0
        self.pupil_y = 0
        self.face_scale = 1.0
        self.expression_timer = 0
        
        # Expression presets
        self.current_expression = "happy"
        self.mouth_type = "smile"  # smile, big_smile, sad, surprised, pout, heart
        self.eyebrow_type = "normal"  # normal, raised, sad, angry, surprised
        
        # Lip sync variables
        self.current_viseme = Viseme.SILENCE
        self.viseme_timer = 0
        self.viseme_duration = 0
        self.lip_sync_enabled = False
        self.phoneme_map = self._create_phoneme_map()
        self.phoneme_queue = []  # Queue for processing phonemes over time
        self.phoneme_queue_index = 0
        
    def set_expression(self, expression):
        """Set predefined expressions"""
        self.current_expression = expression
        self.expression_timer = 0
        
        # Reset all features
        self.has_blue_eyes = False
        self.has_cheeks = False
        self.has_ears = False
        self.has_eyebrows = False
        self.has_eyelids = False
        self.has_hair = False
        self.has_iris = True
        self.has_mouth = True
        self.has_pupils = True
        self.has_nose = False
        self.white_face = False
        self.eye_offset_x = 0
        self.eye_offset_y = 0
        self.mouth_type = "smile"
        self.eyebrow_type = "normal"
        
        if expression == "baseline":
            self.has_iris = False
            self.eye_state = EyeState.NORMAL
            
        elif expression == "happy":
            self.has_blue_eyes = True
            self.has_cheeks = True
            self.has_iris = True
            self.eye_state = EyeState.NORMAL
            self.mouth_type = "big_smile"
            
        elif expression == "cute":
            self.has_cheeks = True
            self.has_eyebrows = True
            self.has_iris = True
            self.has_ears = True
            self.eye_state = EyeState.SMALL
            self.mouth_type = "smile"
            self.eyebrow_type = "normal"
            
        elif expression == "surprised":
            self.has_eyebrows = True
            self.has_iris = True
            self.eye_state = EyeState.RAISED
            self.mouth_type = "surprised"
            self.eyebrow_type = "raised"
            
        elif expression == "sleepy":
            self.has_eyelids = True
            self.has_cheeks = True
            self.eye_state = EyeState.SMALL
            self.mouth_type = "smile"
            
        elif expression == "thinking":
            self.has_eyebrows = True
            self.eye_offset_x = 20
            self.mouth_type = "pout"
            self.eyebrow_type = "normal"
            
        elif expression == "sad":
            self.has_cheeks = True
            self.has_eyebrows = True
            self.has_iris = True
            self.eye_state = EyeState.SMALL
            self.eye_offset_y = 10
            self.mouth_type = "sad"
            self.eyebrow_type = "sad"
            
        elif expression == "excited":
            self.has_blue_eyes = True
            self.has_cheeks = True
            self.has_iris = True
            self.has_eyebrows = True
            self.eye_state = EyeState.RAISED
            self.mouth_type = "big_smile"
            self.eyebrow_type = "raised"
            
        elif expression == "shy":
            self.has_cheeks = True
            self.has_iris = True
            self.has_ears = True
            self.eye_state = EyeState.SMALL
            self.eye_offset_y = 5
            self.mouth_type = "smile"
            
        elif expression == "angry":
            self.has_eyebrows = True
            self.has_iris = True
            self.eye_state = EyeState.SMALL
            self.mouth_type = "pout"
            self.eyebrow_type = "angry"
            
        elif expression == "love":
            self.has_cheeks = True
            self.has_iris = True
            self.eye_state = EyeState.HEART
            self.mouth_type = "smile"
            
        elif expression == "wink":
            self.has_blue_eyes = True
            self.has_cheeks = True
            self.has_iris = True
            self.eye_state = EyeState.WINK_RIGHT
            self.mouth_type = "smile"
            
        elif expression == "confused":
            self.has_eyebrows = True
            self.has_iris = True
            self.eye_offset_x = -15
            self.mouth_type = "pout"
            self.eyebrow_type = "normal"
            
        elif expression == "star_eyes":
            self.has_cheeks = True
            self.has_iris = True
            self.eye_state = EyeState.STAR
            self.mouth_type = "big_smile"
            
    def _create_phoneme_map(self):
        """Create mapping from phonemes/characters to visemes"""
        return {
            # Vowels
            'a': Viseme.A, 'A': Viseme.A,
            'e': Viseme.E, 'E': Viseme.E,
            'i': Viseme.I, 'I': Viseme.I,
            'o': Viseme.O, 'O': Viseme.O,
            'u': Viseme.U, 'U': Viseme.U,
            'y': Viseme.I, 'Y': Viseme.I,  # Y sounds like I
            
            # Consonants - lips together
            'm': Viseme.MBP, 'M': Viseme.MBP,
            'b': Viseme.MBP, 'B': Viseme.MBP,
            'p': Viseme.MBP, 'P': Viseme.MBP,
            
            # Consonants - teeth on lip
            'f': Viseme.FV, 'F': Viseme.FV,
            'v': Viseme.FV, 'V': Viseme.FV,
            
            # Consonants - tongue between teeth
            'th': Viseme.TH, 'Th': Viseme.TH, 'TH': Viseme.TH,
            
            # Consonants - tongue tip
            't': Viseme.TD, 'T': Viseme.TD,
            'd': Viseme.TD, 'D': Viseme.TD,
            
            # Consonants - back of tongue
            'k': Viseme.KG, 'K': Viseme.KG,
            'g': Viseme.KG, 'G': Viseme.KG,
            'c': Viseme.KG, 'C': Viseme.KG,  # Hard C sounds like K
            
            # Consonants - tongue up
            'n': Viseme.NNG, 'N': Viseme.NNG,
            'ng': Viseme.NNG, 'Ng': Viseme.NNG, 'NG': Viseme.NNG,
            
            # Consonants - tongue tip up
            'l': Viseme.L, 'L': Viseme.L,
            
            # Consonants - rounded
            'r': Viseme.R, 'R': Viseme.R,
            
            # Consonants - puckered
            'w': Viseme.WQ, 'W': Viseme.WQ,
            'q': Viseme.WQ, 'Q': Viseme.WQ,
            
            # Consonants - teeth together
            's': Viseme.SZ, 'S': Viseme.SZ,
            'z': Viseme.SZ, 'Z': Viseme.SZ,
            
            # Consonants - puckered forward
            'ch': Viseme.CHSH, 'Ch': Viseme.CHSH, 'CH': Viseme.CHSH,
            'sh': Viseme.CHSH, 'Sh': Viseme.CHSH, 'SH': Viseme.CHSH,
            'j': Viseme.CHSH, 'J': Viseme.CHSH,  # J sounds like CH
            
            # Silence/pause
            ' ': Viseme.SILENCE,
            ',': Viseme.SILENCE,
            '.': Viseme.SILENCE,
            '!': Viseme.SILENCE,
            '?': Viseme.SILENCE,
        }
    
    def set_viseme(self, viseme, duration=5):
        """Set the current viseme for lip sync"""
        self.current_viseme = viseme
        self.viseme_timer = 0
        self.viseme_duration = duration
        self.lip_sync_enabled = True
    
    def set_phoneme(self, phoneme, duration=5):
        """Set viseme based on a phoneme/character"""
        # Handle multi-character phonemes first
        if len(phoneme) >= 2:
            two_char = phoneme[:2].lower()
            if two_char in self.phoneme_map:
                self.set_viseme(self.phoneme_map[two_char], duration)
                return
        
        # Single character
        char = phoneme[0] if phoneme else ' '
        viseme = self.phoneme_map.get(char, Viseme.SILENCE)
        self.set_viseme(viseme, duration)
    
    def speak_text(self, text, phoneme_duration=5):
        """Process text and set visemes for lip sync"""
        # Queue phonemes to be processed over time
        self.phoneme_queue = []
        i = 0
        while i < len(text):
            char = text[i]
            
            # Check for multi-character phonemes
            if i < len(text) - 1:
                two_char = (char + text[i + 1]).lower()
                if two_char in ['th', 'ng', 'ch', 'sh']:
                    self.phoneme_queue.append((char + text[i + 1], phoneme_duration))
                    i += 2
                    continue
            
            self.phoneme_queue.append((char, phoneme_duration))
            i += 1
        
        self.phoneme_queue_index = 0
        self.lip_sync_enabled = True
        
        # Set first phoneme immediately
        if self.phoneme_queue:
            char, duration = self.phoneme_queue[0]
            self.set_phoneme(char, duration)
    
    def blink(self):
        """Trigger a blink"""
        self.blink_timer = self.blink_duration
        
    def update(self):
        """Update animation states"""
        # Auto blink
        if self.auto_blink and random.randint(0, 120) == 0:
            self.blink()
            
        if self.blink_timer > 0:
            self.blink_timer -= 1
        
        # Expression animation
        self.expression_timer += 1
        
        # Lip sync timer and phoneme queue processing
        if self.lip_sync_enabled:
            if self.viseme_timer < self.viseme_duration:
                self.viseme_timer += 1
            else:
                # Move to next phoneme in queue
                if self.phoneme_queue and self.phoneme_queue_index < len(self.phoneme_queue) - 1:
                    self.viseme_timer = 0
                    self.phoneme_queue_index += 1
                    char, duration = self.phoneme_queue[self.phoneme_queue_index]
                    self.set_phoneme(char, duration)
                elif self.phoneme_queue and self.phoneme_queue_index >= len(self.phoneme_queue) - 1:
                    # All phonemes processed - loop back to keep animating
                    # This keeps the lip sync active until TTS completes
                    # Only loop if lip sync is still enabled (TTS hasn't finished)
                    if self.lip_sync_enabled and self.phoneme_queue:
                        # Loop back to last few phonemes to keep animating
                        # This ensures lip sync stays active until TTS finishes
                        loop_start = max(0, len(self.phoneme_queue) - 3)
                        self.phoneme_queue_index = loop_start
                        char, duration = self.phoneme_queue[self.phoneme_queue_index]
                        self.set_phoneme(char, duration)
                        self.viseme_timer = 0
                    else:
                        # Lip sync disabled (TTS finished) - go to silence
                        self.current_viseme = Viseme.SILENCE
                        self.viseme_timer = 0
                        self.phoneme_queue = []
                        self.phoneme_queue_index = 0
                else:
                    # No queue, return to neutral
                    if self.current_viseme != Viseme.SILENCE:
                        self.current_viseme = Viseme.SILENCE
                        self.viseme_timer = 0
            
    def draw_face(self):
        """Draw the complete robot face"""
        # Background (face color) - make it cuter with softer colors
        if self.white_face:
            face_color = CREAM
            border_color = PEACH
        else:
            face_color = PEACH
            border_color = PINK
            
        # Draw face glow effect
        if self.has_glow:
            glow_rect = pygame.Rect(90, 40, 620, 400)
            glow_surface = pygame.Surface((620, 400), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (*PINK[:3], 30), glow_surface.get_rect(), border_radius=50)
            self.screen.blit(glow_surface, (90, 40))
            
        # Draw face rounded rectangle (more rounded, cuter)
        face_rect = pygame.Rect(100, 50, 600, 380)
        pygame.draw.rect(self.screen, face_color, face_rect, border_radius=60)
        pygame.draw.rect(self.screen, border_color, face_rect, 4, border_radius=60)
        
        # Add subtle highlight
        highlight_rect = pygame.Rect(120, 70, 200, 150)
        highlight_surface = pygame.Surface((200, 150), pygame.SRCALPHA)
        pygame.draw.ellipse(highlight_surface, (*WHITE[:3], 40), highlight_surface.get_rect())
        self.screen.blit(highlight_surface, (120, 70))
        
        # Draw ears if enabled (cuter, fluffier)
        if self.has_ears:
            ear_color = ROSE_PINK
            # Left ear (outer)
            pygame.draw.circle(self.screen, ear_color, (75, 230), 35)
            pygame.draw.circle(self.screen, border_color, (75, 230), 35, 3)
            # Left ear (inner)
            pygame.draw.circle(self.screen, PINK, (75, 230), 20)
            # Right ear (outer)
            pygame.draw.circle(self.screen, ear_color, (725, 230), 35)
            pygame.draw.circle(self.screen, border_color, (725, 230), 35, 3)
            # Right ear (inner)
            pygame.draw.circle(self.screen, PINK, (725, 230), 20)
            
        # Draw hair if enabled (cuter, wavier)
        if self.has_hair:
            hair_color = (139, 90, 43)
            hair_outline = (80, 50, 30)
            # Wavy hair pieces
            points1 = [(280, 70), (300, 15), (320, 25), (340, 10), (360, 70)]
            points2 = [(380, 70), (400, 20), (420, 30), (440, 15), (460, 70)]
            points3 = [(480, 70), (500, 25), (520, 35), (540, 20), (560, 70)]
            pygame.draw.polygon(self.screen, hair_color, points1)
            pygame.draw.polygon(self.screen, hair_outline, points1, 2)
            pygame.draw.polygon(self.screen, hair_color, points2)
            pygame.draw.polygon(self.screen, hair_outline, points2, 2)
            pygame.draw.polygon(self.screen, hair_color, points3)
            pygame.draw.polygon(self.screen, hair_outline, points3, 2)
            
        # Draw eyes
        self.draw_eyes()
        
        # Draw eyebrows if enabled (with different types)
        if self.has_eyebrows:
            eyebrow_color = (80, 50, 30) if self.white_face else (200, 150, 100)
            thickness = 5
            
            # Eyebrow positions (centered above eyes)
            # Left eyebrow centered above left eye (center at ~310), right eyebrow centered above right eye (center at ~490)
            left_eyebrow_x = 260  # Left eyebrow arc center ~310, width 100, so x = 310 - 50 = 260
            right_eyebrow_x = 440  # Right eyebrow arc center ~490, width 100, so x = 490 - 50 = 440
            
            if self.eyebrow_type == "raised":
                # Raised eyebrows (surprised)
                pygame.draw.arc(self.screen, eyebrow_color, (left_eyebrow_x, 110, 100, 50), 0.3, math.pi - 0.3, thickness)
                pygame.draw.arc(self.screen, eyebrow_color, (right_eyebrow_x, 110, 100, 50), 0.3, math.pi - 0.3, thickness)
            elif self.eyebrow_type == "sad":
                # Sad eyebrows (inverted)
                pygame.draw.arc(self.screen, eyebrow_color, (left_eyebrow_x, 140, 100, 50), math.pi + 0.3, 2*math.pi - 0.3, thickness)
                pygame.draw.arc(self.screen, eyebrow_color, (right_eyebrow_x, 140, 100, 50), math.pi + 0.3, 2*math.pi - 0.3, thickness)
            elif self.eyebrow_type == "angry":
                # Angry eyebrows (angled down)
                pygame.draw.line(self.screen, eyebrow_color, (left_eyebrow_x + 10, 130), (left_eyebrow_x + 50, 150), thickness)
                pygame.draw.line(self.screen, eyebrow_color, (right_eyebrow_x + 10, 130), (right_eyebrow_x + 50, 150), thickness)
            else:
                # Normal eyebrows
                pygame.draw.arc(self.screen, eyebrow_color, (left_eyebrow_x, 125, 100, 50), 0.2, math.pi - 0.2, thickness)
                pygame.draw.arc(self.screen, eyebrow_color, (right_eyebrow_x, 125, 100, 50), 0.2, math.pi - 0.2, thickness)
            
        # Draw nose if enabled (cuter, smaller)
        if self.has_nose:
            nose_color = (200, 150, 150) if self.white_face else (180, 120, 120)
            # Cute small nose
            pygame.draw.circle(self.screen, nose_color, (400, 280), 6)
            # Nostrils
            pygame.draw.circle(self.screen, nose_color, (397, 282), 2)
            pygame.draw.circle(self.screen, nose_color, (403, 282), 2)
            
        # Draw cheeks if enabled (cuter, with glow)
        if self.has_cheeks:
            cheek_color = ROSE_PINK
            # Left cheek (with glow)
            glow_surface = pygame.Surface((60, 60), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*cheek_color[:3], 100), (30, 30), 30)
            self.screen.blit(glow_surface, (190, 270))
            pygame.draw.circle(self.screen, cheek_color, (220, 300), 25)
            pygame.draw.circle(self.screen, PINK, (220, 300), 18)
            # Right cheek (with glow)
            glow_surface2 = pygame.Surface((60, 60), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface2, (*cheek_color[:3], 100), (30, 30), 30)
            self.screen.blit(glow_surface2, (550, 270))
            pygame.draw.circle(self.screen, cheek_color, (580, 300), 25)
            pygame.draw.circle(self.screen, PINK, (580, 300), 18)
            
        # Draw mouth if enabled (with different types)
        if self.has_mouth:
            mouth_color = (150, 100, 100) if self.white_face else (200, 150, 150)
            thickness = 5
            
            # Lip sync takes priority if enabled
            if self.lip_sync_enabled and self.current_viseme != Viseme.SILENCE:
                self.draw_viseme_mouth(mouth_color, thickness)
            elif self.mouth_type == "big_smile":
                # Big happy smile
                pygame.draw.arc(self.screen, mouth_color, (310, 310, 180, 80), math.pi, 2*math.pi, thickness)
                # Add teeth
                pygame.draw.arc(self.screen, WHITE, (330, 330, 140, 50), math.pi, 2*math.pi, 3)
            elif self.mouth_type == "sad":
                # Sad mouth (inverted)
                pygame.draw.arc(self.screen, mouth_color, (320, 340, 160, 60), 0, math.pi, thickness)
            elif self.mouth_type == "surprised":
                # Surprised mouth (circle)
                pygame.draw.circle(self.screen, mouth_color, (400, 350), 15, thickness)
            elif self.mouth_type == "pout":
                # Pouty mouth
                pygame.draw.arc(self.screen, mouth_color, (320, 345, 160, 40), math.pi, 2*math.pi, thickness)
            elif self.mouth_type == "heart":
                # Heart mouth (small)
                points = [(400, 350), (390, 340), (380, 350), (400, 365), (420, 350), (410, 340)]
                pygame.draw.polygon(self.screen, DEEP_PINK, points)
            else:
                # Normal smile
                pygame.draw.arc(self.screen, mouth_color, (320, 325, 160, 60), math.pi, 2*math.pi, thickness)
    
    def draw_viseme_mouth(self, mouth_color, thickness):
        """Draw mouth shape based on current viseme"""
        center_x, center_y = 400, 350
        
        if self.current_viseme == Viseme.SILENCE:
            # Closed/neutral mouth
            pygame.draw.line(self.screen, mouth_color, (360, center_y), (440, center_y), thickness)
            
        elif self.current_viseme == Viseme.A:
            # Ah - wide open, tall
            pygame.draw.ellipse(self.screen, mouth_color, (340, 320, 120, 60), thickness)
            # Add tongue
            pygame.draw.ellipse(self.screen, (220, 150, 150), (360, 335, 80, 30))
            
        elif self.current_viseme == Viseme.E:
            # Eh - medium open, wide
            pygame.draw.ellipse(self.screen, mouth_color, (350, 330, 100, 50), thickness)
            
        elif self.current_viseme == Viseme.I:
            # Ee - wide smile, teeth showing
            pygame.draw.arc(self.screen, mouth_color, (320, 325, 160, 50), math.pi, 2*math.pi, thickness)
            # Add teeth
            pygame.draw.arc(self.screen, WHITE, (340, 335, 120, 40), math.pi, 2*math.pi, 2)
            
        elif self.current_viseme == Viseme.O:
            # Oh - rounded, medium open
            pygame.draw.circle(self.screen, mouth_color, (center_x, center_y), 25, thickness)
            pygame.draw.circle(self.screen, (220, 150, 150), (center_x, center_y), 18)
            
        elif self.current_viseme == Viseme.U:
            # Oo - very rounded, puckered
            pygame.draw.circle(self.screen, mouth_color, (center_x, center_y), 20, thickness)
            # Add pucker lines
            for i in range(3):
                offset = (i - 1) * 8
                pygame.draw.line(self.screen, mouth_color, 
                               (center_x - 15 + offset, center_y - 5),
                               (center_x - 15 + offset, center_y + 5), 2)
            
        elif self.current_viseme == Viseme.MBP:
            # M, B, P - lips pressed together
            pygame.draw.line(self.screen, mouth_color, (360, center_y - 3), (440, center_y - 3), thickness + 2)
            pygame.draw.line(self.screen, mouth_color, (360, center_y + 3), (440, center_y + 3), thickness + 2)
            
        elif self.current_viseme == Viseme.FV:
            # F, V - upper teeth on lower lip
            pygame.draw.arc(self.screen, mouth_color, (360, center_y - 5, 80, 20), 0, math.pi, thickness)
            pygame.draw.line(self.screen, WHITE, (370, center_y), (430, center_y), 2)  # Teeth
            
        elif self.current_viseme == Viseme.TH:
            # Th - tongue between teeth
            pygame.draw.arc(self.screen, mouth_color, (360, center_y - 8, 80, 16), 0, math.pi, thickness)
            pygame.draw.ellipse(self.screen, (220, 150, 150), (375, center_y - 3, 50, 6))  # Tongue
            
        elif self.current_viseme == Viseme.TD:
            # T, D - tongue tip up
            pygame.draw.arc(self.screen, mouth_color, (350, 330, 100, 40), 0, math.pi, thickness)
            pygame.draw.circle(self.screen, (220, 150, 150), (center_x, center_y - 5), 8)  # Tongue tip
            
        elif self.current_viseme == Viseme.KG:
            # K, G - back of tongue
            pygame.draw.ellipse(self.screen, mouth_color, (350, 330, 100, 50), thickness)
            pygame.draw.ellipse(self.screen, (220, 150, 150), (370, 340, 60, 30))  # Back tongue
            
        elif self.current_viseme == Viseme.NNG:
            # N, NG - tongue up
            pygame.draw.arc(self.screen, mouth_color, (350, 330, 100, 40), 0, math.pi, thickness)
            pygame.draw.ellipse(self.screen, (220, 150, 150), (360, center_y - 10, 80, 20))  # Tongue up
            
        elif self.current_viseme == Viseme.L:
            # L - tongue tip up
            pygame.draw.arc(self.screen, mouth_color, (350, 330, 100, 40), 0, math.pi, thickness)
            pygame.draw.circle(self.screen, (220, 150, 150), (center_x, center_y - 8), 10)  # Tongue tip
            
        elif self.current_viseme == Viseme.R:
            # R - rounded
            pygame.draw.ellipse(self.screen, mouth_color, (360, 335, 80, 30), thickness)
            
        elif self.current_viseme == Viseme.WQ:
            # W, Q - very puckered
            pygame.draw.circle(self.screen, mouth_color, (center_x, center_y), 15, thickness)
            # Multiple pucker lines
            for i in range(5):
                offset = (i - 2) * 6
                pygame.draw.line(self.screen, mouth_color,
                               (center_x - 12 + offset, center_y - 8),
                               (center_x - 12 + offset, center_y + 8), 2)
            
        elif self.current_viseme == Viseme.SZ:
            # S, Z - teeth together, slight smile
            pygame.draw.arc(self.screen, mouth_color, (340, 330, 120, 40), math.pi, 2*math.pi, thickness)
            pygame.draw.line(self.screen, WHITE, (360, center_y - 5), (440, center_y - 5), 2)  # Upper teeth
            pygame.draw.line(self.screen, WHITE, (360, center_y + 5), (440, center_y + 5), 2)  # Lower teeth
            
        elif self.current_viseme == Viseme.CHSH:
            # CH, SH - puckered forward
            pygame.draw.ellipse(self.screen, mouth_color, (360, 335, 80, 35), thickness)
            # Forward pucker
            for i in range(3):
                offset = (i - 1) * 10
                pygame.draw.line(self.screen, mouth_color,
                               (center_x - 5 + offset, center_y - 10),
                               (center_x + 5 + offset, center_y + 10), 3)
            
        elif self.current_viseme == Viseme.OPEN:
            # Wide open
            pygame.draw.ellipse(self.screen, mouth_color, (330, 310, 140, 80), thickness)
            pygame.draw.ellipse(self.screen, (220, 150, 150), (350, 325, 100, 50))  # Inside
            
    def draw_eyes(self):
        """Draw eyes with various states"""
        eye_color = LIGHT_BLUE if self.has_blue_eyes else WHITE
        if self.white_face:
            eye_color = (220, 220, 220)
            
        pupil_color = BLACK if not self.white_face else (100, 100, 100)
        
        # Eye positions (centered on screen)
        # Screen center is 400, eye width is 85, spacing between eye centers ~180
        # Left eye center: 400 - 90 = 310, so left eye x = 310 - 42.5 = 267.5
        # Right eye center: 400 + 90 = 490, so right eye x = 490 - 42.5 = 447.5
        left_eye_x = 268 + self.eye_offset_x
        right_eye_x = 448 + self.eye_offset_x
        eye_y = 200 + self.eye_offset_y
        
        # Determine eye size based on state
        if self.eye_state == EyeState.SMALL or (self.blink_timer > 0 and self.eye_state != EyeState.WINK_LEFT and self.eye_state != EyeState.WINK_RIGHT):
            eye_width, eye_height = 80, 40
            eye_y += 20
        elif self.eye_state == EyeState.OVAL:
            eye_width, eye_height = 60, 90
            eye_y -= 10
        elif self.eye_state == EyeState.RAISED:
            eye_width, eye_height = 95, 95
            eye_y -= 20
        elif self.eye_state == EyeState.FAR:
            left_eye_x -= 30
            right_eye_x += 30
            eye_width, eye_height = 70, 70
        else:
            eye_width, eye_height = 85, 85
            
        # Blinking animation
        if self.blink_timer > 0 and self.eye_state not in [EyeState.WINK_LEFT, EyeState.WINK_RIGHT]:
            eye_height = max(5, eye_height - (self.blink_timer * 3))
            
        # Draw eyes based on state
        if self.eye_state == EyeState.HEART:
            # Heart eyes
            self.draw_heart_eye(left_eye_x + eye_width/2, eye_y + eye_height/2, 40)
            self.draw_heart_eye(right_eye_x + eye_width/2, eye_y + eye_height/2, 40)
        elif self.eye_state == EyeState.STAR:
            # Star eyes
            self.draw_star_eye(left_eye_x + eye_width/2, eye_y + eye_height/2, 40)
            self.draw_star_eye(right_eye_x + eye_width/2, eye_y + eye_height/2, 40)
        elif self.eye_state == EyeState.WINK_LEFT:
            # Wink left eye closed
            self.draw_wink_eye(left_eye_x, eye_y, eye_width, eye_height, eye_color, pupil_color)
            # Right eye open
            self.draw_normal_eye(right_eye_x, eye_y, eye_width, eye_height, eye_color, pupil_color)
        elif self.eye_state == EyeState.WINK_RIGHT:
            # Left eye open
            self.draw_normal_eye(left_eye_x, eye_y, eye_width, eye_height, eye_color, pupil_color)
            # Wink right eye closed
            self.draw_wink_eye(right_eye_x, eye_y, eye_width, eye_height, eye_color, pupil_color)
        elif self.eye_state != EyeState.CLOSED or self.blink_timer > 0:
            # Normal eyes
            self.draw_normal_eye(left_eye_x, eye_y, eye_width, eye_height, eye_color, pupil_color)
            self.draw_normal_eye(right_eye_x, eye_y, eye_width, eye_height, eye_color, pupil_color)
                    
        # Draw eyelids if enabled
        if self.has_eyelids:
            eyelid_color = PEACH if self.white_face else (180, 150, 150)
            # Left eyelid
            pygame.draw.arc(self.screen, eyelid_color, 
                          (left_eye_x - 10, eye_y - 40, eye_width + 20, 60), 
                          0, math.pi, 4)
            # Right eyelid
            pygame.draw.arc(self.screen, eyelid_color, 
                          (right_eye_x - 10, eye_y - 40, eye_width + 20, 60), 
                          0, math.pi, 4)
    
    def draw_normal_eye(self, x, y, width, height, eye_color, pupil_color):
        """Draw a normal eye"""
        # Eye highlight
        highlight_x = x + width * 0.3
        highlight_y = y + height * 0.3
        pygame.draw.circle(self.screen, WHITE, (int(highlight_x), int(highlight_y)), 8)
        
        # Main eye
        pygame.draw.ellipse(self.screen, eye_color, (x, y, width, height))
        pygame.draw.ellipse(self.screen, (150, 150, 150), (x, y, width, height), 3)
        
        # Draw iris and pupil if enabled
        if self.has_pupils and self.blink_timer == 0:
            pupil_size = 18 if self.eye_state != EyeState.SMALL else 12
            center_x = int(x + width/2 + self.pupil_x)
            center_y = int(y + height/2 + self.pupil_y)
            
            # Iris
            if self.has_iris:
                iris_color = BLUE if not self.has_blue_eyes else (50, 150, 255)
                if self.white_face:
                    iris_color = (150, 150, 200)
                pygame.draw.circle(self.screen, iris_color, (center_x, center_y), pupil_size + 10, 2)
            
            # Pupil
            pygame.draw.circle(self.screen, pupil_color, (center_x, center_y), pupil_size)
            
            # Pupil highlight
            pygame.draw.circle(self.screen, WHITE, (center_x - 3, center_y - 3), 4)
    
    def draw_wink_eye(self, x, y, width, height, eye_color, pupil_color):
        """Draw a winking eye"""
        # Draw closed eye as a curved line
        pygame.draw.arc(self.screen, (100, 100, 100), 
                      (x, y + height/2 - 5, width, 10), 
                      0, math.pi, 4)
        # Add eyelashes
        for i in range(3):
            offset = (i - 1) * 15
            pygame.draw.line(self.screen, (80, 80, 80), 
                           (x + width/2 + offset, y + height/2 - 5),
                           (x + width/2 + offset, y + height/2 - 15), 2)
    
    def draw_heart_eye(self, center_x, center_y, size):
        """Draw a heart-shaped eye"""
        # Heart shape - two circles on top, triangle on bottom
        # Top left circle
        pygame.draw.circle(self.screen, DEEP_PINK, (int(center_x - size * 0.15), int(center_y - size * 0.15)), int(size * 0.3))
        # Top right circle
        pygame.draw.circle(self.screen, DEEP_PINK, (int(center_x + size * 0.15), int(center_y - size * 0.15)), int(size * 0.3))
        # Bottom triangle (heart point)
        heart_points = [
            (int(center_x), int(center_y + size * 0.4)),
            (int(center_x - size * 0.4), int(center_y + size * 0.1)),
            (int(center_x + size * 0.4), int(center_y + size * 0.1))
        ]
        pygame.draw.polygon(self.screen, DEEP_PINK, heart_points)
        # Outline
        pygame.draw.circle(self.screen, (200, 50, 100), (int(center_x - size * 0.15), int(center_y - size * 0.15)), int(size * 0.3), 2)
        pygame.draw.circle(self.screen, (200, 50, 100), (int(center_x + size * 0.15), int(center_y - size * 0.15)), int(size * 0.3), 2)
        pygame.draw.polygon(self.screen, (200, 50, 100), heart_points, 2)
        # Add sparkle
        pygame.draw.circle(self.screen, WHITE, (int(center_x), int(center_y)), 6)
    
    def draw_star_eye(self, center_x, center_y, size):
        """Draw a star-shaped eye"""
        # Star shape
        points = []
        for i in range(10):
            angle = i * math.pi / 5 - math.pi / 2
            if i % 2 == 0:
                r = size * 0.5
            else:
                r = size * 0.25
            x = center_x + r * math.cos(angle)
            y = center_y + r * math.sin(angle)
            points.append((x, y))
        pygame.draw.polygon(self.screen, YELLOW, points)
        pygame.draw.polygon(self.screen, ORANGE, points, 2)
        # Add center sparkle
        pygame.draw.circle(self.screen, WHITE, (int(center_x), int(center_y)), 8)
            
    def move_pupils(self, x, y):
        """Move pupils to look at a position"""
        # Limit pupil movement
        max_offset = 15
        self.pupil_x = max(-max_offset, min(max_offset, x))
        self.pupil_y = max(-max_offset, min(max_offset, y))
    
    def enable_lip_sync(self, enabled=True):
        """Enable or disable lip sync mode"""
        self.lip_sync_enabled = enabled
        if not enabled:
            self.current_viseme = Viseme.SILENCE
    
    def process_phoneme_timing(self, phoneme, start_time, end_time, current_time):
        """Process phoneme with timing information from TTS
        Useful for TTS libraries that provide phoneme timing
        
        Args:
            phoneme: The phoneme character or string
            start_time: Start time in seconds
            end_time: End time in seconds
            current_time: Current playback time in seconds
        """
        if start_time <= current_time < end_time:
            duration = int((end_time - start_time) * FPS)
            self.set_phoneme(phoneme, max(1, duration))


# ============================================================================
# TTS INTEGRATION EXAMPLES
# ============================================================================
# 
# Example 1: Using pyttsx3 (offline TTS)
# ----------------------------------------------------------------------------
# import pyttsx3
# 
# def speak_with_lip_sync(robot, text):
#     engine = pyttsx3.init()
#     
#     # Process text character by character
#     for i, char in enumerate(text):
#         robot.set_phoneme(char, 5)  # 5 frames per character
#         # You'll need to sync with actual speech timing
#     
#     engine.say(text)
#     engine.runAndWait()
#     robot.enable_lip_sync(False)
#
# Example 2: Using Windows SAPI with phoneme callbacks
# ----------------------------------------------------------------------------
# import win32com.client
# 
# def on_phoneme(robot, phoneme, duration_ms):
#     duration_frames = int((duration_ms / 1000.0) * FPS)
#     robot.set_phoneme(phoneme, duration_frames)
# 
# Example 3: Manual phoneme timing (for any TTS)
# ----------------------------------------------------------------------------
# def speak_text_synced(robot, text, phoneme_list):
#     """
#     phoneme_list: List of tuples (phoneme, duration_ms)
#     Example: [('h', 50), ('e', 100), ('l', 80), ('l', 80), ('o', 150)]
#     """
#     robot.enable_lip_sync(True)
#     for phoneme, duration_ms in phoneme_list:
#         duration_frames = int((duration_ms / 1000.0) * FPS)
#         robot.set_phoneme(phoneme, duration_frames)
#         # In real implementation, wait for duration_ms
#
# Example 4: Simple character-based (works with any TTS)
# ----------------------------------------------------------------------------
# def speak_simple(robot, text):
#     robot.enable_lip_sync(True)
#     robot.speak_text(text, phoneme_duration=5)
#     # Call your TTS function here
#     # After TTS completes, call: robot.enable_lip_sync(False)
# ============================================================================


def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Robot Face")
    clock = pygame.time.Clock()
    
    robot = RobotFace(screen)
    robot.set_expression("happy")
    
    # Animation variables
    pupil_angle = 0
    
    font = pygame.font.Font(None, 24)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                # Expression hotkeys
                if event.key == pygame.K_1:
                    robot.set_expression("baseline")
                elif event.key == pygame.K_2:
                    robot.set_expression("happy")
                elif event.key == pygame.K_3:
                    robot.set_expression("cute")
                elif event.key == pygame.K_4:
                    robot.set_expression("surprised")
                elif event.key == pygame.K_5:
                    robot.set_expression("sleepy")
                elif event.key == pygame.K_6:
                    robot.set_expression("thinking")
                elif event.key == pygame.K_7:
                    robot.set_expression("sad")
                elif event.key == pygame.K_8:
                    robot.set_expression("excited")
                elif event.key == pygame.K_9:
                    robot.set_expression("shy")
                elif event.key == pygame.K_0:
                    robot.set_expression("angry")
                elif event.key == pygame.K_l:
                    robot.set_expression("love")
                elif event.key == pygame.K_k:
                    robot.set_expression("wink")
                elif event.key == pygame.K_u:
                    robot.set_expression("confused")
                elif event.key == pygame.K_s:
                    robot.set_expression("star_eyes")
                    
                # Feature toggles
                elif event.key == pygame.K_b:
                    robot.blink()
                elif event.key == pygame.K_c:
                    robot.has_cheeks = not robot.has_cheeks
                elif event.key == pygame.K_e:
                    robot.has_ears = not robot.has_ears
                elif event.key == pygame.K_h:
                    robot.has_hair = not robot.has_hair
                elif event.key == pygame.K_n:
                    robot.has_nose = not robot.has_nose
                elif event.key == pygame.K_w:
                    robot.white_face = not robot.white_face
                elif event.key == pygame.K_SPACE:
                    robot.auto_blink = not robot.auto_blink
                elif event.key == pygame.K_t:
                    # Test lip sync
                    robot.enable_lip_sync(True)
                    robot.speak_text("Hello, I am a cute robot!", phoneme_duration=4)
                elif event.key == pygame.K_x:
                    # Disable lip sync
                    robot.enable_lip_sync(False)
                    
        # Animate pupils in circular motion
        pupil_angle += 0.02
        robot.move_pupils(
            math.cos(pupil_angle) * 8,
            math.sin(pupil_angle) * 8
        )
        
        # Update robot
        robot.update()
        
        # Draw everything
        screen.fill(WHITE)
        robot.draw_face()
        
        # Draw instructions
        instructions = [
            "Expressions:",
            "1: Baseline  2: Happy  3: Cute",
            "4: Surprised  5: Sleepy  6: Thinking",
            "7: Sad  8: Excited  9: Shy  0: Angry",
            "L: Love  K: Wink  U: Confused  S: Star Eyes",
            "",
            "Features:",
            "B: Blink  C: Cheeks  E: Ears",
            "H: Hair  N: Nose  W: White/Black Face",
            "Space: Auto-blink",
            "",
            "Lip Sync:",
            "T: Test lip sync  X: Disable"
        ]
        
        y_offset = 10
        for instruction in instructions:
            text = font.render(instruction, True, (100, 100, 100))
            screen.blit(text, (10, y_offset))
            y_offset += 25
            
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()

if __name__ == "__main__":
    main()