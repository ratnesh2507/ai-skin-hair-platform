import { motion } from "framer-motion";

interface Product {
  _id: string;
  name: string;
  price: number;
  imageUrl?: string;
  description?: string;
}

interface Props {
  products: Product[];
}

export default function ProductGrid({ products }: Props) {
  if (!products || products.length === 0) {
    return (
      <div className="bg-white rounded-2xl border border-brand-100 shadow-sm p-8">
        <h3 className="text-xl font-semibold text-brand-700 mb-2">
          Recommended Products
        </h3>
        <p className="text-gray-500 text-sm">
          No products found for your condition.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl border border-brand-100 shadow-sm p-8">
      <h3 className="text-xl font-semibold text-brand-700 mb-6">
        Recommended Products
      </h3>

      <div className="grid md:grid-cols-3 gap-6">
        {products.map((product) => (
          <motion.div
            key={product._id}
            whileHover={{ y: -4 }}
            className="border border-brand-100 rounded-xl p-4 hover:shadow-md transition"
          >
            <div className="h-32 bg-brand-50 rounded-lg mb-4 flex items-center justify-center text-gray-400 text-sm">
              {product.imageUrl ? (
                <img
                  src={product.imageUrl}
                  alt={product.name}
                  className="h-full object-contain"
                />
              ) : (
                "No Image"
              )}
            </div>

            <h4 className="font-medium text-gray-800">{product.name}</h4>

            {product.description && (
              <p className="text-gray-500 text-xs mt-1">
                {product.description}
              </p>
            )}

            <p className="text-brand-700 font-semibold mt-2">
              ₹{product.price}
            </p>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
