import pandas as pd
import numpy as np


class DGPSpec:
    def __init__(self, struct: dict, params: dict, genr: dict, tags: dict):
        self._struct = struct  # Structure of the DGP (e.g. {'Type': 'AR', 'p': 1})
        self._params = params  # Parameters for the DGP (e.g. {'AR': [0.5]})
        self._genr = genr      # Metadata about the generator (e.g. {'sample_size': 100, 'error_dp': 1.0})
        self._tags = tags      # Properties or tags for the DGP (e.g. {'stationary': True, 'seasonal': False})
    
    @property
    def struct(self):
        return self._struct.copy()
    
    @property
    def params(self):
        return self._params.copy()
    
    @property
    def genr(self):
        return self._genr.copy()
    
    @property
    def tags(self):
        return self._tags.copy()

class DGPBuilder:
    def __init__(self):
        self._struct = dict()  # Mapping of structure components (e.g. 'p', 'q', etc.)
        self._params = {'AR': [0.5]} # Mapping of parameters for each structure component
        self._genr = {'sample_size': 100, 'error_dp': 1.0} # Metadata about the generator
        self._tags = dict() # Properties or tags for the generator(e.g. 'stationary': True, 'seasonal': False)
    
    def with_ar(self, p: int | list, ar_params: list):
        '''Configure the generator to use an AR(p) process with specified parameters.
        Args:
            p (int or list): The order of the AR process. if list, specifies lags.
            ar_params (list): The coefficients for the AR process.
            Returns:
            '''
        if not self._struct.get('Type'):
            self._struct['Type'] = 'AR'
        elif self._struct['Type'] == 'MA':
            self._struct['Type'] = 'ARMA'
        self._struct['p'] = p
        self._params['AR'] = ar_params
        return self
    
    def with_ma(self, q: int | list, ma_params: list):
        '''Configure the generator to use an MA(q) process with specified parameters.
        Args:
            q (int or list): The order of the MA process. if list, specifies lags.
            ma_params (list): The coefficients for the MA process.
        '''
        if not self._struct.get('Type'):
            self._struct['Type'] = 'MA'
        elif self._struct['Type'] == 'AR':
            self._struct['Type'] = 'ARMA'
        self._struct['q'] = q
        self._params['MA'] = ma_params
        return self
    
    def with_size(self, size: int):
        '''Set the sample size for the generator.
        Args:
            size (int): The desired sample size.
        '''
        self._genr['sample_size'] = size
        return self
    
    def with_error_dp(self, dp: float):
        '''Set the differential privacy level for the error term.
        Args:
            dp (float): The desired differential privacy level.
        '''
        self._genr['error_dp'] = dp
        return self

    def with_seed(self, seed: int):
        '''Set the random seed for the generator.
        Args:
            seed (int): The desired random seed.
        '''
        self._genr['seed'] = seed
        return self
    
    def build(self) -> DGPSpec:
        return DGPSpec(
            struct=self._struct,
            params=self._params,
            genr=self._genr,
            tags=self._tags
        )

class DGPGenerator: 
    def __init__(self, spec: DGPSpec):
        self._spec = spec
    
    @property
    def spec(self):
        return self._spec

    def simulate(self, seed = 42) -> pd.Series:
        '''Simulate a time series based on the DGP specification.
        Args:
            seed (int): Seed for random number generation.
        Example:
            spec = DGPBuilder().with_ar(1, [0.7]).with_size(200).with_error_dp(1.0).build()
            dgp = DGPGenerator(spec)
            series = dgp.simulate(seed=42)
        '''

        n = self._spec._genr['sample_size']
        error_dp = self._spec._genr['error_dp']
        np.random.seed(seed)
        errors = np.random.normal(0, error_dp, n)

        p = self._spec._struct.get('p', 0)
        q = self._spec._struct.get('q', 0)
        series = np.zeros(n)

        for t in range(n):
            ar = 0
            ma = 0
            if isinstance(p, int) and p > 0:
                ar = sum(self._spec._params['AR'][i] * series[t-i-1] for i in range(p) if t - i - 1 >= 0)
            elif isinstance(p, list):
                ar = sum(self._spec._params['AR'][i] * series[t-p[i]] for i in range(len(p)) if t - p[i] >= 0) # e.g. [1, 12] for models like yt = phi1*yt-1 + phi12*yt-12 + et
            if isinstance(q, int) and q > 0:
                ma = sum(self._spec._params['MA'][i] * errors[t-i-1] for i in range(1, min(q+1, t+1)))
            elif isinstance(q, list):
                ma = sum(self._spec._params['MA'][i] * errors[t-q[i]] for i in range(len(q)) if t - q[i] >= 0) # assume q is sorted
            series[t] = ar + ma + errors[t]

        return pd.Series(series)
    
class DGPTrainer:
    # Randomly generate multiple DGP specs
    pass

    