
import { useEffect, useRef, useState } from 'react'

import {
  Bot,
  Send,
  Trash2,
  User,
  AlertTriangle
} from 'lucide-react'


interface Message {

  id: string
  role: 'user' | 'assistant'
  content: string
  mode?: string

}


interface AssistantResponse {

  success: boolean
  model: string
  answer: string
  mode: string

}


const suggestedQuestions = [

  'Analyze my current system condition.',

  'Why is my laptop running slowly?',

  'How can I safely free up storage?',

  'Explain my current diagnostic warnings.'

]


export default function AIAssistant() {

  const [messages, setMessages] =
    useState<Message[]>([])

  const [question, setQuestion] =
    useState('')

  const [loading, setLoading] =
    useState(false)

  const [error, setError] =
    useState('')

  const requestRef =
    useRef<AbortController | null>(null)

  const chatRef =
    useRef<HTMLDivElement>(null)


  useEffect(() => {

    if (chatRef.current) {

      chatRef.current.scrollTop =
        chatRef.current.scrollHeight

    }

  }, [messages, loading])


  useEffect(() => {

    return () => {
      requestRef.current?.abort()
    }

  }, [])


  async function sendMessage(text: string) {

    const input = text.trim()

    if (
      !input ||
      input.length > 2000 ||
      requestRef.current
    ) return


    const controller = new AbortController()

    requestRef.current = controller

    setError('')

    setLoading(true)

    setQuestion('')


    const userMessage: Message = {

      id: crypto.randomUUID(),

      role: 'user',

      content: input

    }


    setMessages(previous => [
      ...previous,
      userMessage
    ])


    const timeout = setTimeout(() => {

      controller.abort()

    }, 180000)


    try {

      const response = await fetch(

        'http://127.0.0.1:8000/api/assistant',

        {

          method: 'POST',

          headers: {

            'Content-Type': 'application/json'

          },

          body: JSON.stringify({

            question: input

          }),

          signal: controller.signal

        }

      )


      if (!response.ok) {

        throw new Error(
          `Backend error: ${response.status}`
        )

      }


      const result: AssistantResponse =
        await response.json()


      const assistantMessage: Message = {

        id: crypto.randomUUID(),

        role: 'assistant',

        content: result.answer,

        mode: result.mode

      }


      setMessages(previous => [

        ...previous,

        assistantMessage

      ])


    } catch {

      setError(

        controller.signal.aborted

          ? 'The request timed out. Try a shorter question.'

          : 'Unable to connect to FixMate Assistant. Check FastAPI and Ollama.'

      )


      setQuestion(input)


    } finally {

      clearTimeout(timeout)

      requestRef.current = null

      setLoading(false)

    }

  }


  return (

    <section
      className="panel assistant-section"
      id="ai-assistant"
    >

      <div className="event-header">

        <div>

          <h2>

            <Bot size={22} />

            FixMate Assistant

          </h2>

          <p className="muted small">

            Local AI troubleshooting
            using your device's system readings.

          </p>

        </div>


        <button

          className="secondary-button"

          disabled={loading || messages.length === 0}

          onClick={() => {

            setMessages([])

            setError('')

            setQuestion('')

          }}

        >

          <Trash2 size={16} />

          Clear chat

        </button>

      </div>


      <div className="assistant-model-bar">

        <span>AI model</span>

        <strong>Qwen 2.5 3B</strong>

        <span className="local-model-label">

          Local processing

        </span>

      </div>


      <div

        className="chat-container"

        ref={chatRef}

        role="log"

        aria-live="polite"

      >


        {messages.length === 0 && (

          <div className="assistant-welcome">

            <div className="assistant-icon">

              <Bot size={32} />

            </div>


            <h3>

              How can I help with your computer?

            </h3>


            <p>

              Ask a question to analyze your
              device's current condition.

            </p>


            <div className="suggestion-grid">

              {suggestedQuestions.map(item => (

                <button

                  key={item}

                  disabled={loading}

                  className="suggestion-button"

                  onClick={() => sendMessage(item)}

                >

                  {item}

                </button>

              ))}

            </div>

          </div>

        )}


        {messages.map(message => (

          <div

            key={message.id}

            className={`chat-message ${message.role}`}

          >

            <div className="chat-avatar">

              {message.role === 'assistant'

                ? <Bot size={19} />

                : <User size={19} />

              }

            </div>


            <div className="message-content">

              <div className="message-heading">

                <strong>

                  {message.role === 'assistant'

                    ? 'FixMate Assistant'

                    : 'You'

                  }

                </strong>


                {message.mode && (

                  <span

                    className={
                      message.mode !== 'Rule-based fallback'
                        ? 'message-mode'
                        : 'message-mode fallback-mode'
                    }

                  >

                    {message.mode}

                  </span>

                )}

              </div>


              <div className="message-text">

                {message.content}

              </div>

            </div>

          </div>

        ))}


        {loading && (

          <div className="chat-message assistant">

            <div className="chat-avatar">

              <Bot size={19} />

            </div>

            <div className="message-content">

              <strong>FixMate Assistant</strong>

              <p className="muted small">

                Analyzing system readings
                and generating a response...

              </p>

            </div>

          </div>

        )}

      </div>


      {error && (

        <div

          className="error-banner"

          role="alert"

        >

          <AlertTriangle size={18} />

          {error}

        </div>

      )}


      <form

        className="chat-input-area"

        onSubmit={event => {

          event.preventDefault()

          sendMessage(question)

        }}

      >

        <textarea

          aria-label="Ask FixMate Assistant"

          placeholder="Ask about your computer..."

          value={question}

          maxLength={2000}

          rows={2}

          disabled={loading}

          onChange={event => {

            setQuestion(event.target.value)

          }}

          onKeyDown={event => {

            if (
              event.key === 'Enter' &&
              !event.shiftKey &&
              !event.nativeEvent.isComposing
            ) {

              event.preventDefault()

              sendMessage(question)

            }

          }}

        />


        <button

          type="submit"

          disabled={
            loading || !question.trim()
          }

        >

          <Send size={18} />

          Send

        </button>

      </form>


      <div className="assistant-footer">

        Each question uses a fresh system scan.
        AI responses may contain errors.
        Review recommendations before acting.

      </div>

    </section>

  )

}
