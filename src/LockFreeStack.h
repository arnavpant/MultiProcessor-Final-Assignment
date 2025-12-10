#ifndef LOCK_FREE_STACK_H
#define LOCK_FREE_STACK_H

#include <atomic>
#include <optional>
#include <vector>
#include <mutex>

class LockFreeStack {
private:
    struct Node {
        int value;
        Node* next;
        Node(int v) : value(v), next(nullptr) {}
    };

    std::atomic<Node*> head;
    
    // Simple deferred deletion for memory safety
    std::vector<Node*> retired_nodes;
    std::mutex retired_mutex;

public:
    LockFreeStack() : head(nullptr) {}

    ~LockFreeStack() {
        Node* current = head.load();
        while (current != nullptr) {
            Node* temp = current;
            current = current->next;
            delete temp;
        }
        
        // Clean up retired nodes
        for (Node* node : retired_nodes) {
            delete node;
        }
    }

    void push(int value) {
        Node* new_node = new Node(value);
        Node* old_head = head.load();
        
        do {
            new_node->next = old_head;
        } while (!head.compare_exchange_weak(old_head, new_node));
    }

    std::optional<int> pop() {
        Node* old_head = head.load();
        
        while (old_head != nullptr) {
            Node* new_head = old_head->next;
            if (head.compare_exchange_weak(old_head, new_head)) {
                int value = old_head->value;
                
                // Defer deletion to avoid ABA and use-after-free issues
                {
                    std::lock_guard<std::mutex> lock(retired_mutex);
                    retired_nodes.push_back(old_head);
                }
                
                return value;
            }
        }
        
        return std::nullopt;
    }

    bool isEmpty() {
        return head.load() == nullptr;
    }
};

#endif
