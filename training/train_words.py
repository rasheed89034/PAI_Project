from train_common import main

if __name__ == "__main__":
    main(name="words", npz_name="words", split_name="words_split",
         feature_set="two_hand", copies=20, baseline=True)