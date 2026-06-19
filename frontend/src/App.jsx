import { useEffect, useMemo, useState } from 'react'
import { api } from './api'

const initialProduct = { name: '', sku: '', price: '', quantity_in_stock: '', description: '' }
const initialCustomer = { full_name: '', email: '', phone_number: '' }

function App() {
  const [dashboard, setDashboard] = useState(null)
  const [products, setProducts] = useState([])
  const [customers, setCustomers] = useState([])
  const [orders, setOrders] = useState([])
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [productForm, setProductForm] = useState(initialProduct)
  const [customerForm, setCustomerForm] = useState(initialCustomer)
  const [selectedOrderProducts, setSelectedOrderProducts] = useState([{ product_id: '', quantity: 1 }])
  const [orderCustomerId, setOrderCustomerId] = useState('')

  async function loadData() {
    try {
      const [dashboardData, productData, customerData, orderData] = await Promise.all([
        api.getDashboard(),
        api.listProducts(),
        api.listCustomers(),
        api.listOrders(),
      ])
      setDashboard(dashboardData)
      setProducts(productData)
      setCustomers(customerData)
      setOrders(orderData)
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const lowStockCount = useMemo(() => dashboard?.low_stock_products?.length || 0, [dashboard])

  async function handleCreateProduct(event) {
    event.preventDefault()
    setError('')
    setMessage('')
    try {
      await api.createProduct({
        ...productForm,
        price: Number(productForm.price),
        quantity_in_stock: Number(productForm.quantity_in_stock),
      })
      setProductForm(initialProduct)
      setMessage('Product created successfully')
      await loadData()
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleCreateCustomer(event) {
    event.preventDefault()
    setError('')
    setMessage('')
    try {
      await api.createCustomer(customerForm)
      setCustomerForm(initialCustomer)
      setMessage('Customer created successfully')
      await loadData()
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleCreateOrder(event) {
    event.preventDefault()
    setError('')
    setMessage('')
    try {
      await api.createOrder({
        customer_id: Number(orderCustomerId),
        items: selectedOrderProducts.map((item) => ({
          product_id: Number(item.product_id),
          quantity: Number(item.quantity),
        })),
      })
      setOrderCustomerId('')
      setSelectedOrderProducts([{ product_id: '', quantity: 1 }])
      setMessage('Order created and inventory updated')
      await loadData()
    } catch (err) {
      setError(err.message)
    }
  }

  async function deleteProduct(id) {
    await api.deleteProduct(id)
    setMessage('Product deleted')
    await loadData()
  }

  async function deleteCustomer(id) {
    await api.deleteCustomer(id)
    setMessage('Customer deleted')
    await loadData()
  }

  async function deleteOrder(id) {
    await api.deleteOrder(id)
    setMessage('Order cancelled')
    await loadData()
  }

  return (
    <div className="app-shell">
      <div className="bg-layer bg-layer-one" aria-hidden="true" />
      <div className="bg-layer bg-layer-two" aria-hidden="true" />
      <div className="bg-layer bg-layer-three" aria-hidden="true" />
      <aside className="hero-panel">
        <div className="brand-mark">SF</div>
        <p className="eyebrow">StockFlow</p>
        <h1>Inventory &amp; order management for products, customers, and stock.</h1>
        <p className="hero-copy">
          A clean business admin workspace for products, customers, orders, and live inventory control.
        </p>
        <div className="hero-stats">
          <div><strong>{dashboard?.total_products ?? 0}</strong><span>Products</span></div>
          <div><strong>{dashboard?.total_customers ?? 0}</strong><span>Customers</span></div>
          <div><strong>{dashboard?.total_orders ?? 0}</strong><span>Orders</span></div>
          <div><strong>{lowStockCount}</strong><span>Low stock</span></div>
        </div>
      </aside>

      <main className="content-grid">
        <header className="topbar">
          <div>
            <p className="eyebrow">React · FastAPI · PostgreSQL · Docker</p>
            <h2>Manage stock, orders, and customers from one dashboard.</h2>
          </div>
          <button className="ghost" onClick={loadData}>Refresh data</button>
        </header>

        {message && <div className="banner success">{message}</div>}
        {error && <div className="banner error">{error}</div>}

        <section className="card">
          <h3>Products</h3>
          <form className="grid-form" onSubmit={handleCreateProduct}>
            <input placeholder="Product name" value={productForm.name} onChange={(e) => setProductForm({ ...productForm, name: e.target.value })} />
            <input placeholder="SKU" value={productForm.sku} onChange={(e) => setProductForm({ ...productForm, sku: e.target.value })} />
            <input type="number" step="0.01" placeholder="Price" value={productForm.price} onChange={(e) => setProductForm({ ...productForm, price: e.target.value })} />
            <input type="number" min="0" placeholder="Quantity" value={productForm.quantity_in_stock} onChange={(e) => setProductForm({ ...productForm, quantity_in_stock: e.target.value })} />
            <input className="full" placeholder="Description" value={productForm.description} onChange={(e) => setProductForm({ ...productForm, description: e.target.value })} />
              <button className="primary" type="submit">Add product</button>
          </form>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Name</th><th>SKU</th><th>Price</th><th>Stock</th><th /></tr></thead>
              <tbody>
                {products.map((product) => (
                  <tr key={product.id} className={product.quantity_in_stock <= 5 ? 'low-stock' : ''}>
                    <td>{product.name}</td>
                    <td>{product.sku}</td>
                    <td>${Number(product.price).toFixed(2)}</td>
                    <td>{product.quantity_in_stock}</td>
                    <td><button className="link" onClick={() => deleteProduct(product.id)}>Delete</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="two-col">
          <article className="card">
            <h3>Customers</h3>
            <form className="stack-form" onSubmit={handleCreateCustomer}>
              <input placeholder="Full name" value={customerForm.full_name} onChange={(e) => setCustomerForm({ ...customerForm, full_name: e.target.value })} />
              <input placeholder="Email address" value={customerForm.email} onChange={(e) => setCustomerForm({ ...customerForm, email: e.target.value })} />
              <input placeholder="Phone number" value={customerForm.phone_number} onChange={(e) => setCustomerForm({ ...customerForm, phone_number: e.target.value })} />
              <button className="primary" type="submit">Add customer</button>
            </form>
            <ul className="list">
              {customers.map((customer) => (
                <li key={customer.id}>
                  <div>
                    <strong>{customer.full_name}</strong>
                    <span>{customer.email}</span>
                  </div>
                  <button className="link" onClick={() => deleteCustomer(customer.id)}>Delete</button>
                </li>
              ))}
            </ul>
          </article>

          <article className="card">
            <h3>Create order</h3>
            <form className="stack-form" onSubmit={handleCreateOrder}>
              <select value={orderCustomerId} onChange={(e) => setOrderCustomerId(e.target.value)}>
                <option value="">Select customer</option>
                {customers.map((customer) => <option key={customer.id} value={customer.id}>{customer.full_name}</option>)}
              </select>
              {selectedOrderProducts.map((item, index) => (
                <div className="order-row" key={index}>
                  <select value={item.product_id} onChange={(e) => {
                    const next = [...selectedOrderProducts]
                    next[index].product_id = e.target.value
                    setSelectedOrderProducts(next)
                  }}>
                    <option value="">Select product</option>
                    {products.map((product) => <option key={product.id} value={product.id}>{product.name} ({product.quantity_in_stock} in stock)</option>)}
                  </select>
                  <input type="number" min="1" value={item.quantity} onChange={(e) => {
                    const next = [...selectedOrderProducts]
                    next[index].quantity = e.target.value
                    setSelectedOrderProducts(next)
                  }} />
                </div>
              ))}
              <button className="secondary" type="button" onClick={() => setSelectedOrderProducts([...selectedOrderProducts, { product_id: '', quantity: 1 }])}>Add line item</button>
              <button className="primary" type="submit">Place order</button>
            </form>
          </article>
        </section>

        <section className="card">
          <h3>Orders</h3>
          <div className="order-list">
            {orders.map((order) => (
              <div key={order.id} className="order-card">
                <div>
                  <strong>Order #{order.id}</strong>
                  <span>{order.customer_name || `Customer ${order.customer_id}`}</span>
                  <span>{order.items?.length || 0} item(s)</span>
                </div>
                <div>
                  <span>Status: {order.status}</span>
                  <span>Total: ${Number(order.total_amount).toFixed(2)}</span>
                  <button className="link" onClick={() => deleteOrder(order.id)}>Cancel</button>
                  <details>
                    <summary>View details</summary>
                    <ul className="order-items">
                      {(order.items || []).map((item) => (
                        <li key={item.id}>
                          {item.product_name || item.sku || `Product ${item.product_id}`} x {item.quantity} — ${Number(item.line_total).toFixed(2)}
                        </li>
                      ))}
                    </ul>
                  </details>
                </div>
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  )
}

export default App
