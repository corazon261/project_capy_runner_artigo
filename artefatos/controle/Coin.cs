using System;
using UnityEngine;

namespace Items
{
    [RequireComponent(typeof(Collider2D))]
    public class Coin : MonoBehaviour
    {
        private const string PlayerTag = "Player";

        [SerializeField] private int value = 1;
        [SerializeField] private AudioClip pickupSound;

        private bool collected;

        private void OnTriggerEnter2D(Collider2D other)
        {
            if (collected || !other.CompareTag(PlayerTag))
            {
                return;
            }

            if (!other.TryGetComponent(out CoinWallet wallet))
            {
                return;
            }

            collected = true;
            wallet.Add(value);

            if (pickupSound != null)
            {
                AudioSource.PlayClipAtPoint(pickupSound, transform.position);
            }

            gameObject.SetActive(false);
        }
    }

    public class CoinWallet : MonoBehaviour
    {
        [SerializeField] private int coins;

        public event Action<int> CoinsChanged;

        public int Coins => coins;

        public void Add(int amount)
        {
            if (amount <= 0)
            {
                return;
            }

            coins += amount;
            CoinsChanged?.Invoke(coins);
        }
    }
}
