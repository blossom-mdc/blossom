.. _scaling:

Scaling
=======

We notice that there are NaN in the features, therefore we drop rows with NaNs.

Then, We scale the features and the biomass,
because having them in the same range helps the training algorithm.
We transform their distributions to have mean 0 and std deviation 1 on the training dataet.
From the results of section :ref:`biomass_distribution_train_val_test`,
we choose  to use a power transform to transform the biomass distribution into a normalized gaussian,
see also https://scikit-learn.org/0.24/modules/preprocessing.html#preprocessing
We normalize the distribution of the features, which already look gaussian, using a standard scaler.
Interestingly the rvi median seems to have some outliers,
but we have neglected this in a first approximation.


After scaling the features and the biomass,
We compute also the correlation matrix on the scaled features and biomass,
and we notice that rvi median is uncorrelated with the biomass,
while vv and vh have a modest correlation with the biomass, and are quite correlated among each other

.. image:: ./output/correlation_training.png
  :width: 400
  :alt: Correlation matrix of features and biomass

