"""Cut Ina's flood-watch mantle and the signal vane she braids into her hair."""


def flood_watch(c):
    c.group = c.head
    # Tall and narrow like a river tern's plume. This is a brass gauge pin worn
    # diagonally through the back of the braid rather than a hat.
    c.rod("flood watch signal pin", [
        ((-.094, .077, 1.685), .010, .008),
        ((-.183, .084, 1.819), .009, .007),
        ((-.246, .087, 1.929), .004, .004),
    ], "gold", 5)
    c.fold("carved river vane", [
        (-.168, .083, 1.798), (-.170, .080, 1.853),
        (-.201, .082, 1.894), (-.200, .085, 1.867),
        (-.247, .087, 1.931), (-.233, .089, 1.870),
        (-.247, .088, 1.875), (-.217, .087, 1.828),
    ], "linen", .009)
    c.group = c.body
    for side in (-1, 1):
        # These overlapping leaves make a raised collar with a cream lining and
        # give her broad, wind-caught shoulders from both sides of the scene.
        c.fold("turned watch collar", [
            (side*.056,-.154,1.294), (side*.088,-.062,1.423),
            (side*.186,.077,1.490), (side*.248,.102,1.363),
            (side*.133,-.107,1.253),
        ], "linen", .013)
        c.fold("storm mantle shoulder", [
            (side*.082,-.140,1.285), (side*.185,.086,1.435),
            (side*.267,.125,1.298), (side*.303,.089,1.161),
            (side*.284,.031,1.183), (side*.265,-.063,1.081),
            (side*.157,-.144,1.140),
        ], "cuff", .024)
        c.fold("split storm mantle tail", [
            (side*.075,.109,1.358), (side*.235,.108,1.286),
            (side*.240,.184,1.041), (side*.313,.234,.683),
            (side*.231,.227,.731), (side*.183,.223,.635),
            (side*.048,.166,1.013),
        ], "coat", .022)
        # A narrow hanging collar ribbon passes through her watch clasp.
        c.fold("night watch collar ribbon", [
            (side*.088,-.143,1.344), (side*.111,-.127,1.326),
            (side*.030,-.187,1.160), (side*.010,-.190,1.176),
        ], "gold", .003)
    c.fold("watch clasp rim", [
        (0,-.197,1.187), (.041,-.197,1.140), (0,-.198,1.088), (-.041,-.197,1.140),
    ], "gold", .012)
    c.fold("pewter watch stone", [
        (0,-.210,1.168), (.023,-.211,1.140), (0,-.211,1.111), (-.023,-.211,1.140),
    ], "metal", .009)
