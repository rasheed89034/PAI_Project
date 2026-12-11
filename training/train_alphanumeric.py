from train_common import main

if __name__ == "__main__":
    main(name="alphanumeric", npz_name="alphanumeric", split_name="alphanumeric_split",
         feature_set="single", copies=4, baseline=False)