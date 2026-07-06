from app.ml.features import FeatureExtractor, jaccard_similarity, numeric_consistency


def test_jaccard_similarity():
    assert jaccard_similarity(["a", "b"], ["b", "c"]) == 1 / 3


def test_numeric_consistency():
    assert numeric_consistency("The answer is 42 ms", "It takes 42 ms") == 1.0
    assert numeric_consistency("The answer is 42 ms", "It takes 10 ms") == 0.0


def test_feature_extractor_without_bert():
    extractor = FeatureExtractor(enable_bert=False)
    features = extractor.extract_one(
        "Caching reduces database calls and latency.",
        "Caching lowers latency by avoiding repeated database calls.",
        ["caching", "database", "latency"],
    )
    assert len(features) == len(extractor.feature_names)
    assert features[4] == 1.0
