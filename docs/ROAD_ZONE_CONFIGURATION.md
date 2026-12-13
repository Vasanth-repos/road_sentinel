# Road zone configuration

Example zones are created in `ai_engine.synthetic.default_calibration()`. Production configuration must be operator-authored, versioned and tied to an authorized source and resolution. Active lanes require a permitted direction; parking and shoulder zones take precedence over obstruction classification.

Zone geometry must be non-empty, valid and have positive area. Unknown or overlapping geometry is treated conservatively and requires review.
