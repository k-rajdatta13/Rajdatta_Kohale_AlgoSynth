class RubiksCube:
    """
    Physical-mode Rubik's Cube model.

    - Slot identity: unordered (UR == RU) for lookup, ordered for orientation.
    - Assignments: sequential swaps.
    - Orientation basis priority:
        1. U / D
        2. F / B
        3. R / L
    """

    # =====================================================
    # EDGE DEFINITIONS
    # =====================================================

    EDGE_SLOT_TO_INDEX = {
        'UF': 1, 'UR': 2, 'UB': 3, 'UL': 4,
        'RF': 5, 'RB': 6, 'LB': 7, 'LF': 8,
        'DF': 9, 'DR': 10, 'DB': 11, 'DL': 12,
    }
    INDEX_TO_EDGE_SLOT = {v: k for k, v in EDGE_SLOT_TO_INDEX.items()}

    EDGE_COLORS = {
        'UF': ('W','G'), 'UR': ('W','R'), 'UB': ('W','B'), 'UL': ('W','O'),
        'RF': ('R','G'), 'RB': ('R','B'), 'LB': ('O','B'), 'LF': ('O','G'),
        'DF': ('Y','G'), 'DR': ('Y','R'), 'DB': ('Y','B'), 'DL': ('Y','O'),
    }

    EDGE_STICKERS = {
        # U layer
        1: (('U', 2, 1), ('F', 0, 1)),  # UF
        2: (('U', 1, 2), ('R', 0, 1)),  # UR
        3: (('U', 0, 1), ('B', 0, 1)),  # UB
        4: (('U', 1, 0), ('L', 0, 1)),  # UL
        # Middle layer
        5: (('R', 1, 2), ('F', 1, 2)),  # RF
        6: (('R', 1, 0), ('B', 1, 0)),  # RB
        7: (('L', 1, 2), ('B', 1, 2)),  # LB
        8: (('L', 1, 0), ('F', 1, 0)),  # LF
        # D layer
        9: (('D', 0, 1), ('F', 2, 1)),  # DF
        10: (('D', 1, 2), ('R', 2, 1)), # DR
        11: (('D', 2, 1), ('B', 2, 1)), # DB
        12: (('D', 1, 0), ('L', 2, 1)), # DL
    }

    # =====================================================
    # CORNER DEFINITIONS
    # =====================================================
    
    # Standard slot indices (U layer 1-4, D layer 5-8)
    CORNER_SLOT_TO_INDEX = {
        'URF': 1, 'UFL': 2, 'ULB': 3, 'UBR': 4,
        'DFR': 5, 'DLF': 6, 'DBL': 7, 'DRB': 8,
    }
    INDEX_TO_CORNER_SLOT = {v: k for k, v in CORNER_SLOT_TO_INDEX.items()}

    # Standard corner colors (Order: U/D, F/B, R/L)
    CORNER_COLORS = {
        'URF': ('W', 'R', 'G'), 'UFL': ('W', 'G', 'O'),
        'ULB': ('W', 'O', 'B'), 'UBR': ('W', 'B', 'R'),
        'DFR': ('Y', 'G', 'R'), 'DLF': ('Y', 'O', 'G'),
        'DBL': ('Y', 'B', 'O'), 'DRB': ('Y', 'R', 'B'),
    }

    # Sticker mapping: (Face, Row, Col) for (Color1, Color2, Color3)
    # Coordinate system: U/D Row 0=Back/Front, Col 0=Left/Right logic
    CORNER_STICKERS = {
        # U Layer
        1: (('U', 2, 2), ('R', 0, 0), ('F', 0, 2)), # URF
        2: (('U', 2, 0), ('F', 0, 0), ('L', 0, 2)), # UFL
        3: (('U', 0, 0), ('L', 0, 0), ('B', 0, 2)), # ULB
        4: (('U', 0, 2), ('B', 0, 0), ('R', 0, 2)), # UBR
        
        # D Layer 
        # (D Row 0 is Front, D Row 2 is Back)
        5: (('D', 0, 2), ('F', 2, 2), ('R', 2, 0)), # DFR
        6: (('D', 0, 0), ('L', 2, 2), ('F', 2, 0)), # DLF
        7: (('D', 2, 0), ('B', 2, 2), ('L', 2, 0)), # DBL
        8: (('D', 2, 2), ('R', 2, 2), ('B', 2, 0)), # DRB
    }

    # =====================================================
    # INIT / RESET
    # =====================================================

    def __init__(self):
        self.reset_logic()
        self.reset_faces()
        self.update_faces_from_logic()

    def reset_logic(self):
        # Edges
        self.edges_perm = {i: i for i in range(1, 13)}
        self.edges_ori  = {i: 0 for i in range(1, 13)}
        
        # Corners
        self.corners_perm = {i: i for i in range(1, 9)}
        self.corners_ori = {i: 0 for i in range(1, 9)}

    def reset_faces(self):
        self.faces = {
            'U': [['M']*3 for _ in range(3)],
            'D': [['M']*3 for _ in range(3)],
            'F': [['M']*3 for _ in range(3)],
            'B': [['M']*3 for _ in range(3)],
            'L': [['M']*3 for _ in range(3)],
            'R': [['M']*3 for _ in range(3)],
        }

        # Set centers
        for f, col in {'U': 'W', 'D': 'Y', 'F': 'G', 'B': 'B', 'L': 'O', 'R': 'R'}.items():
            self.faces[f][1][1] = col

    # =====================================================
    # CANONICAL HELPERS
    # =====================================================

    def canonical_edge_slot(self, s):
        if s in self.EDGE_SLOT_TO_INDEX: return s
        rs = s[::-1]
        if rs in self.EDGE_SLOT_TO_INDEX: return rs
        raise ValueError(f"Invalid edge slot: {s}")
        
    def get_corner_twist_and_canonical(self, s):
        """
        Input: 'RFU'
        Output: ('URF', 1) 
        Twist is 0 if match, 1 if shifted once right, 2 if shifted twice.
        Canonical always starts with U or D.
        """
        # Generate all cyclic rotations
        rots = [s, s[1:]+s[0], s[2:]+s[:2]]
        
        for i, r in enumerate(rots):
            if r in self.CORNER_SLOT_TO_INDEX:
                return r, i
        
        raise ValueError(f"Invalid corner slot: {s}")

    # =====================================================
    # PHYSICAL SWAPS
    # =====================================================

    def set_edge_assignments(self, assignments):
        """
        assignments: list of ("UF", "FD") tuples.
        """
        for src, dst in assignments:
            src_c = self.canonical_edge_slot(src)
            dst_c = self.canonical_edge_slot(dst)
            
            # 0 = Normal, 1 = Flipped
            src_flip = 1 if src != src_c else 0
            dst_flip = 1 if dst != dst_c else 0
            
            s_idx = self.EDGE_SLOT_TO_INDEX[src_c]
            d_idx = self.EDGE_SLOT_TO_INDEX[dst_c]
            
            # Swap permutation
            self.edges_perm[s_idx], self.edges_perm[d_idx] = \
                self.edges_perm[d_idx], self.edges_perm[s_idx]
                
            # Update orientation (XOR logic for edges)
            if src_flip != dst_flip:
                self.edges_ori[self.edges_perm[s_idx]] ^= 1
                self.edges_ori[self.edges_perm[d_idx]] ^= 1

        self.update_faces_from_logic()

    def set_corner_assignments(self, assignments):
        """
        assignments: list of ("URF", "RDF") tuples.
        Order of letters determines twist!
        """
        for src, dst in assignments:
            src_c, src_twist = self.get_corner_twist_and_canonical(src)
            dst_c, dst_twist = self.get_corner_twist_and_canonical(dst)
            
            s_idx = self.CORNER_SLOT_TO_INDEX[src_c]
            d_idx = self.CORNER_SLOT_TO_INDEX[dst_c]
            
            # Swap Permutation
            self.corners_perm[s_idx], self.corners_perm[d_idx] = \
                self.corners_perm[d_idx], self.corners_perm[s_idx]
            
            # Update Orientation
            # Logic: New Ori = (Old Ori + (Dst_Twist - Src_Twist)) % 3
            twist_diff = (dst_twist - src_twist) % 3
            
            p1 = self.corners_perm[s_idx]
            p2 = self.corners_perm[d_idx]
            
            self.corners_ori[p1] = (self.corners_ori[p1] + twist_diff) % 3
            self.corners_ori[p2] = (self.corners_ori[p2] + twist_diff) % 3
            
        self.update_faces_from_logic()

    # =====================================================
    # RENDERING
    # =====================================================

    def update_faces_from_logic(self):
        # Clear non-center stickers
        for f in self.faces:
            for r in range(3):
                for c in range(3):
                    if r != 1 or c != 1:
                        self.faces[f][r][c] = ' '

        # --- 1. EDGES ---
        for dst_slot_idx, piece_idx in self.edges_perm.items():
            # Get canonical colors
            c0, c1 = self.EDGE_COLORS[self.INDEX_TO_EDGE_SLOT[piece_idx]]
            
            # Apply orientation flip
            if self.edges_ori[piece_idx] == 1:
                c0, c1 = c1, c0
                
            # Paint
            (s0, s1) = self.EDGE_STICKERS[dst_slot_idx]
            self.faces[s0[0]][s0[1]][s0[2]] = c0
            self.faces[s1[0]][s1[1]][s1[2]] = c1

        # --- 2. CORNERS ---
        for dst_slot_idx, piece_idx in self.corners_perm.items():
            # Get canonical colors
            colors = list(self.CORNER_COLORS[self.INDEX_TO_CORNER_SLOT[piece_idx]])
            
            # Apply orientation twist
            # 0=ABC, 1=CAB, 2=BCA (Cyclic shift right based on sticker order)
            twist = self.corners_ori[piece_idx]
            # Rotate list: a twist of 1 means the 1st color moves to 2nd position?
            # Standard def: Twist 1 (clockwise) -> Colors shift right.
            colors = colors[-twist:] + colors[:-twist]
            
            # Paint
            stickers = self.CORNER_STICKERS[dst_slot_idx]
            for i in range(3):
                f, r, c = stickers[i]
                self.faces[f][r][c] = colors[i]

    # =====================================================
    # DEBUG
    # =====================================================

    def debug_state(self):
        print("Edges Perm  :", self.edges_perm)
        print("Edges Ori   :", self.edges_ori)
        print("Corners Perm:", self.corners_perm)
        print("Corners Ori :", self.corners_ori)