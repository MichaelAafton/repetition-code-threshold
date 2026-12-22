import pymatching
import stim
import numpy as np


def build_decoder(circuit):
    dem = circuit.detector_error_model(decompose_errors=True)
    matching = pymatching.Matching.from_detector_error_model(dem)
    return matching
def decode_circuit(circuit, matching, shots, seed=None):
    sampler = circuit.compile_detector_sampler(seed=seed)
    detectors, observables = sampler.sample(shots=shots, separate_observables=True)
    predictions = matching.decode_batch(detectors)
    return detectors, observables, predictions
def count_logical_errors(observables, predictions):
    count = np.count_nonzero(observables != predictions)
    return count
def logical_error_rate(logical_errors, shots):
    p_logical = logical_errors/shots
    return p_logical


