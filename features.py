def engineer(data):
    x = data.copy()
    x['avg_mileage'] = (x.citympg + x.highwaympg) / 2
    x['power_to_weight'] = x.horsepower / x.curbweight
    x['car_volume'] = x.carlength * x.carwidth * x.carheight
    x['engine_per_cylinder'] = x.enginesize / x.cylindernumber
    x['power_per_engine_size'] = x.horsepower / x.enginesize
    return x
