"""Front-sheet matte in registered source pixels. Repaint neither interior nor ink."""
def front_matte(source):
    rgb = source.astype(np.float32)
    paper = np.median(rgb[:, :50], axis=1)[:, None, :]
    ink = paper - rgb
    strength = ink.max(axis=2)
    # Locate the outside and actual enclosed negative spaces. A cool highlight
    # in the ear, shoe, iris or coat is NOT a hole even at the paper value.
    _, labels = cv2.connectedComponents((strength <= 16).astype('uint8'), connectivity=4)
    holes = [(0, 0), (332, 82), (223, 231), (422, 244),
             (461, 322), (188, 324), (445, 346), (204, 353),
             (178, 391), (463, 384), (160, 406), (486, 403)]
    # Confirmed paper islands between the temple strands; not the lower-left ink.
    holes += [(229, 172), (428, 186)]
    outside = np.isin(labels, [labels[y, x] for x, y in holes])
    if any(labels[y, x] == 0 for x, y in holes):
        raise ValueError('front-sheet registration changed')
    # Detached noise is not part of the illustration.
    _, cc, stats, _ = cv2.connectedComponentsWithStats((~outside).astype('uint8'))
    solid = cc == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    depth = cv2.distanceTransform(solid.astype('uint8'), cv2.DIST_L2, 5)
    # Treat the first confident contour pixel as ink, NEVER continue stripping
    # inward to the pale paint behind it. Only immediate boundary pixels qualify.
    donor = np.maximum(1, cv2.dilate(strength.astype('float32'), np.ones((3, 3), 'uint8')))
    frac = np.clip(strength / donor, 0, 1)
    # A strongly pigmented line sample must remain fully opaque. A paper-
    # coloured sharpening overshoot outside it has no positive ink coverage.
    frac = np.where((frac >= .82) | (strength >= 95), 1., frac)
    edge = (depth > 0) & (depth <= 1.41)
    outside_near = ~solid & cv2.dilate(solid.astype('uint8'), np.ones((3, 3), 'uint8')).astype(bool)
    coverage = np.where(solid, 1., 0.)
    coverage[edge] = frac[edge]
    valid = outside_near & (strength > 4) & (donor > 22)
    coverage[valid] = frac[valid]
    alpha = np.rint(255 * coverage).astype('uint8')
    color = source.copy()
    partial = (alpha > 0) & (alpha < 255)
    color[partial] = np.clip(np.rint((paper - ink / np.maximum(coverage[:, :, None], .02))[partial]), 0, 255)
    return color, alpha
